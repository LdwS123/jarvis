"""Les ordres simples, sans Claude : « descends », « ouvre Safari », « nouvel onglet », « monte le volume »,
« quelle heure est-il ». Ils partent dès que la phrase est finie, sans modèle, sans capture d'écran : quelques
millisecondes au lieu de plusieurs secondes.

Le gros du temps de Steve, c'est Claude (1,3 à 3 s par tour). Pour un geste que tout le monde comprend d'un mot,
ce détour ne sert à rien. C'est l'idée qui rend les agents d'écran « instantanés » : un chemin court, sans modèle,
pour le simple, et le modèle pour tout le reste. (Idée reprise d'opensky, licence MIT, © 2026 Saad Kamal et les
contributeurs d'Opensky : sa table de commandes locales ; le code ici est réécrit pour Steve.)

Règles de prudence :
- la phrase doit correspondre ENTIÈREMENT à un ordre connu (pas « descends dans la cave voir si… ») : au moindre
  doute, ça part chez Claude, comme avant ;
- rien de destructif : pas de fermeture, pas de suppression, pas d'envoi. Que du défilement, des raccourcis
  clavier inoffensifs, l'ouverture d'une app ou d'un site connu, le volume, et le clic sur un mot vu à l'écran
  (vision.py), jamais sur « envoyer », « payer », « supprimer »… (ceux-là passent par Claude, qui demande) ;
- ta main a la priorité : bouger la souris pendant un enchaînement l'arrête ;
- si le geste échoue (l'app n'existe pas, macOS refuse), `executer` rend None et Claude prend le relais ;
- tout reste sur le Mac : aucune requête, aucune donnée envoyée.

Réglage : JERVIS_INSTANTANE=non pour tout confier à Claude (défaut : oui).
Test : PYTHONPATH=. .venv/bin/python tests/test_instantane.py
"""

from __future__ import annotations

import asyncio
import ctypes
import re
import subprocess
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime

from . import cra

# Modificateurs CoreGraphics (CGEventFlags) et touches (kVK_*, clavier ANSI : les codes ne changent pas selon la langue).
CMD, MAJ, ALT, CTRL = 0x100000, 0x20000, 0x80000, 0x40000
TOUCHES = {"a": 0, "s": 1, "f": 3, "z": 6, "c": 8, "v": 9, "w": 13, "t": 17, "n": 45, "r": 15, "l": 37,
           "tab": 48, "gauche": 123, "droite": 124, "bas": 125, "haut": 126, "[": 33, "]": 30, "+": 24, "-": 27,
           "debut": 115, "fin": 119}

PIXELS_PAR_CRAN = {"peu": 150, "demi": 350, "normal": 500, "page": 900, "beaucoup": 1500}
REPETITION_S = 25     # « encore » ne vaut que juste après un geste
MAX_MOTS = 9          # au-delà, ce n'est plus un ordre sec : c'est une phrase pour Claude


@dataclass(frozen=True)
class Action:
    genre: str                      # defiler | raccourci | ouvrir | site | clic | clic_ici | attente | cra | volume | heure | date | suite
    valeur: object = None           # pixels (+ haut / − bas), (touche, modificateurs), nom d'app, ± ou niveau
    dire: str = ""                  # ce qu'il répond à voix haute (vide : le geste se voit, il ne dit rien)
    repetable: bool = False         # « encore » le refait


@dataclass
class Memoire:
    action: Action | None = None
    quand: float = 0.0


_memoire = Memoire()

# ─────────────────────────── lecture de la phrase ───────────────────────────

POLITESSE = re.compile(r"\b(s'il (te|vous) plait|stp|svp|please|merci|steve|jervis|bien|maintenant|vite)\b")
DEBUT = re.compile(r"^(?:est ce que |(?:peux|pourrais|pourrait|veux|voudrais)[ -]tu |(?:tu |vous )?peux |"
                   r"(?:tu |vous )?pourrais |(?:tu |vous )?veux bien |(?:je veux|je voudrais|j'aimerais|il faut) que tu |"
                   r"sois gentil |fais |va |vas y |vasy |allez |alors |ok |donc |bon |eh bien |euh |m'|t'|me |moi )")
DETERMINANTS = {"le", "la", "les", "l", "un", "une", "des", "du", "de", "mon", "ma", "mes", "ton", "ta", "tes",
                "ce", "cet", "cette", "ces", "notre", "votre", "leur", "son", "sa", "ses", "mes", "au", "aux",
                "ca", "cela", "tout", "toute", "tous", "toutes", "moi", "me", "m", "t", "te"}


def normaliser(texte: str) -> str:
    """Minuscules, sans accents ni ponctuation, sans politesse : « Descends, s'il te plaît ! » → « descends »."""
    t = unicodedata.normalize("NFKD", texte.replace("’", "'")).encode("ascii", "ignore").decode().casefold()
    t = re.sub(r"[^a-z0-9'+ ]", " ", t)
    t = POLITESSE.sub(" ", t)
    t = re.sub(r"\s+", " ", t).strip()
    avant = None
    while avant != t:  # « est-ce que tu peux m'ouvrir Chrome » : plusieurs préambules à la suite
        avant, t = t, DEBUT.sub("", t).strip()
    return t


DEFILE = re.compile(r"(?P<v>descends?|descendre|defile|scrolle|remonte|remonter|monte|monter|plus bas|plus haut|"
                    r"vers le bas|vers le haut|en bas|en haut|tout en bas|tout en haut)"
                    r"(?: (?P<dir>vers le bas|vers le haut))?"
                    r"(?: (?P<deg>un peu|beaucoup|d'une page|d'une demi page|de moitie))?"
                    r"(?: (?P<fin>tout en bas|tout en haut|jusqu'en bas|jusqu'en haut|en bas|en haut))?"
                    r"(?: (?:la page|l'ecran|la fenetre))?")


def _defilement(t: str) -> Action | None:
    m = DEFILE.fullmatch(t)
    if not m:
        return None
    verbe, direction, degre, fin = (m.group(k) or "" for k in ("v", "dir", "deg", "fin"))
    def sens(texte: str) -> str | None:
        return "haut" if re.search(r"mont|haut", texte) else "bas" if re.search(r"desc|bas|defile|scroll", texte) else None

    du_verbe, de_la_fin = sens(f"{verbe} {direction}"), sens(fin)
    if du_verbe and de_la_fin and du_verbe != de_la_fin:  # « monte tout en bas » : contradictoire, Claude tranchera
        return None
    haut = (du_verbe or de_la_fin) == "haut"
    if fin or verbe.startswith(("en ", "tout ")):  # jusqu'au bout : Début / Fin
        return Action("raccourci", (TOUCHES["debut" if haut else "fin"], 0))
    cran = {"un peu": "peu", "beaucoup": "beaucoup", "d'une page": "page", "d'une demi page": "demi",
            "de moitie": "demi"}.get(degre, "normal")
    pixels = PIXELS_PAR_CRAN[cran]
    return Action("defiler", pixels if haut else -pixels, repetable=True)


RACCOURCIS: dict[str, tuple[int, int]] = {
    "copie": (TOUCHES["c"], CMD), "copie ca": (TOUCHES["c"], CMD), "copie la selection": (TOUCHES["c"], CMD),
    "colle": (TOUCHES["v"], CMD), "colle ca": (TOUCHES["v"], CMD),
    # Pas « annule » seul : pour Steve, c'est « annule la tâche en cours ». Ici, seulement la phrase sans ambiguïté.
    "annule la derniere action": (TOUCHES["z"], CMD), "annule la derniere modification": (TOUCHES["z"], CMD),
    "refais": (TOUCHES["z"], CMD | MAJ), "retablis": (TOUCHES["z"], CMD | MAJ),
    "selectionne tout": (TOUCHES["a"], CMD), "tout selectionner": (TOUCHES["a"], CMD),
    "enregistre le document": (TOUCHES["s"], CMD), "sauvegarde le document": (TOUCHES["s"], CMD),  # pas « enregistre » seul : sa mémoire
    "nouvel onglet": (TOUCHES["t"], CMD), "ouvre un nouvel onglet": (TOUCHES["t"], CMD),
    "onglet suivant": (TOUCHES["tab"], CTRL), "onglet precedent": (TOUCHES["tab"], CTRL | MAJ),
    "recharge": (TOUCHES["r"], CMD), "recharge la page": (TOUCHES["r"], CMD), "actualise": (TOUCHES["r"], CMD),
    "actualise la page": (TOUCHES["r"], CMD), "rafraichis": (TOUCHES["r"], CMD),
    "rafraichis la page": (TOUCHES["r"], CMD),
    "page precedente": (TOUCHES["["], CMD), "reviens en arriere": (TOUCHES["["], CMD),
    "page suivante": (TOUCHES["]"], CMD),
    "zoome": (TOUCHES["+"], CMD), "zoom avant": (TOUCHES["+"], CMD),
    "dezoome": (TOUCHES["-"], CMD), "zoom arriere": (TOUCHES["-"], CMD),
    "plein ecran": (TOUCHES["f"], CMD | CTRL), "mets en plein ecran": (TOUCHES["f"], CMD | CTRL),
    "app suivante": (TOUCHES["tab"], CMD), "change d'app": (TOUCHES["tab"], CMD),
    "change d'application": (TOUCHES["tab"], CMD), "application suivante": (TOUCHES["tab"], CMD),
    "bureau suivant": (TOUCHES["droite"], CTRL), "bureau precedent": (TOUCHES["gauche"], CTRL),
}

# Les apps qu'on cite par un autre nom que le leur.
APPS = {"chrome": "Google Chrome", "google chrome": "Google Chrome", "vscode": "Visual Studio Code",
        "vs code": "Visual Studio Code", "code": "Visual Studio Code", "reglages": "System Settings",
        "parametres": "System Settings", "preferences systeme": "System Settings", "calendrier": "Calendar",
        "musique": "Music", "mail": "Mail", "messages": "Messages", "notes": "Notes", "terminal": "Terminal",
        "finder": "Finder", "safari": "Safari", "spotify": "Spotify", "whatsapp": "WhatsApp", "slack": "Slack",
        "discord": "Discord", "cursor": "Cursor", "calculatrice": "Calculator", "plans": "Maps", "photos": "Photos",
        "rappels": "Reminders", "contacts": "Contacts", "facetime": "FaceTime", "zoom": "zoom.us",
        "figma": "Figma", "notion": "Notion", "arc": "Arc", "firefox": "Firefox", "telegram": "Telegram",
        "capcut": "CapCut", "obsidian": "Obsidian", "claude": "Claude", "chatgpt": "ChatGPT"}
OUVRIR = re.compile(r"(?:ouvre|lance|demarre|ouvrir|lancer) (?:l'app(?:lication)? |l'app |l ?'application )?"
                    r"([a-z0-9][a-z0-9 .+&'-]{0,30})")
NOM_VALIDE = re.compile(r"[a-z0-9][a-z0-9 .+&'-]{0,30}")
MOTS_NON_APP = {"ouvre", "lance", "nouvelle", "nouveau", "fichier", "dossier", "lien", "page", "site", "onglet",
                "fenetre", "document", "projet", "conversation", "message", "mail", "email", "video", "photo",
                "url", "adresse", "web", "internet", "google", "youtube", "tab", "agent", "tableau", "bord"}


SITES = {"youtube": "https://www.youtube.com", "google": "https://www.google.com", "gmail": "https://mail.google.com",
         "github": "https://github.com", "linkedin": "https://www.linkedin.com", "instagram": "https://www.instagram.com",
         "twitter": "https://x.com", "x": "https://x.com", "chatgpt": "https://chatgpt.com",
         "claude": "https://claude.ai", "netflix": "https://www.netflix.com", "amazon": "https://www.amazon.fr",
         "wikipedia": "https://fr.wikipedia.org", "google maps": "https://maps.google.com",
         "google drive": "https://drive.google.com", "drive": "https://drive.google.com",
         "agenda": "https://calendar.google.com", "google agenda": "https://calendar.google.com",
         "reddit": "https://www.reddit.com", "hacker news": "https://news.ycombinator.com"}
SITE = re.compile(r"(?:(?:ouvre|ouvrir|lance|aller|va|vas|navigue|naviguer|amene|emmene|affiche)(?: moi)? )?"
                  r"(?:(?:sur|a|vers|le site|la page|de|d'|l'app|l'application|le) ?)*([a-z ]{1,20}?)(?: com| fr)?")


def _site(t: str) -> Action | None:
    """« va sur YouTube », « ouvre Gmail » : l'adresse s'ouvre directement dans le navigateur par défaut. Seulement
    des sites de la liste (jamais une adresse dite à voix haute) : rien de ce qu'on dit ne devient un lien."""
    m = SITE.fullmatch(t)
    # le nom tout seul (« youtube ») ne suffit pas : il faut un verbe ou « sur », sinon un mot entendu en passant
    if m and (nom := m.group(1).strip()) in SITES and t.split()[0] != nom.split()[0]:
        return Action("site", SITES[nom], "")
    return None


# « clique sur Connexion », « appuie sur S'abonner » : le mot est cherché dans ce qu'il voit (vision.py), puis cliqué.
# Rien d'irréversible sans Claude : envoyer, payer, supprimer… partent chez lui (il demande d'abord).
CLIC = re.compile(r"(?:(?:clique|cliquer|clic|appuie|appuyer|tape) (?:sur|dans)|selectionne|choisis) "
                  r"(?:(?:le|la|les|l'|un|une) ?)?(?:(?:bouton|lien|onglet|menu|mot|texte|video|videos|clip|"
                  r"article|chaine|icone|case|champ|photo|image|fichier|dossier|titre|resultat|post)"
                  r"(?: (?:de|du|des|d'|qui s'appelle|appele|appelee) ?(?:(?:le|la|les|l') ?)?)? ?)?(?P<cible>.+)")
# « ouvre la vidéo de Picaré » : une vidéo, un article à l'écran, pas une app.
CLIC_OUVRE = re.compile(r"(?:ouvre|lance|mets) (?:la |le |l'|les )?(?:video|clip|article|post|resultat) "
                        r"(?:(?:de|du|des|d'|qui s'appelle) ?)?(?:(?:le|la|les|l') ?)?(?P<cible>.+)")
# « clique là », « clique ici » : là où est ta souris, sans rien chercher.
# Jamais « appuie » tout seul : une phrase coupée (« tu peux appuyer… » puis « …sur le Picaré ») ne clique pas au hasard.
CLIC_ICI = re.compile(r"(?:clique|cliquer|clic|appuie|appuyer) (?:la|ici|la dessus|ici meme|dessus|la ou je suis|"
                      r"sur (?:ca|la souris|le curseur))")
TOUCHES_NOMMEES = {"entree", "espace", "echap", "echappe", "tab", "tabulation", "retour", "la touche", "le clavier"}
IRREVERSIBLE = re.compile(r"\b(?:envoy\w*|send|pay\w*|achet\w*|buy|command\w*|order|supprim\w*|delete|effac\w*|"
                          r"virement|vir\w*|transf\w*|valid\w*|confirm\w*|publi\w*|post\w*|sign\w*|souscri\w*|"
                          r"abonn\w*|subscribe|accept\w*|install\w*|desinstall\w*|vider|retir\w*|rembours\w*|"
                          r"autoris\w*|allow|oui|yes|ok|approuv\w*|approve)\b")  # dire oui à une demande
CIBLE_MOTS_MAX = 6


def _clic(t: str) -> Action | None:
    if CLIC_ICI.fullmatch(t):
        return Action("clic_ici", None, "", repetable=True)
    m = CLIC.fullmatch(t) or CLIC_OUVRE.fullmatch(t)
    if not m:
        return None
    cible = m.group("cible").strip()
    if (not cible or len(cible.split()) > CIBLE_MOTS_MAX or cible in TOUCHES_NOMMEES
            or cible.startswith(("la touche", "touche ")) or IRREVERSIBLE.search(cible)):
        return None
    return Action("clic", cible, "")


def _ouvrir_site(url: str) -> bool:
    return _ouvrir_app_args(["open", url])


def _ouvrir(t: str) -> Action | None:
    m = OUVRIR.fullmatch(t)
    if not m:
        return None
    nom = m.group(1).strip()
    if nom in {"chrome", "google chrome"}:   # ou celui qui l'a remplacé (Cra…)
        from . import chrome
        return Action("ouvrir", chrome.app(), f"{chrome.app()}.")
    if nom in APPS:
        return Action("ouvrir", APPS[nom], f"{APPS[nom]}.")
    mots = nom.split()
    # « ouvre mon mail », « ouvre le fichier… », « ouvre un nouvel onglet » : ce n'est pas une app, c'est pour Claude.
    if len(mots) > 2 or mots[0] in DETERMINANTS or any(mot in MOTS_NON_APP for mot in mots):
        return None
    if not NOM_VALIDE.fullmatch(nom):
        return None
    return Action("ouvrir", " ".join(mot.capitalize() for mot in mots), "")


def _volume(t: str) -> Action | None:
    if m := re.fullmatch(r"(?:mets? )?(?:le )?(?:volume|son) (?:a|au|sur) (\d{1,3})(?: ?%| pour cent)?", t):
        niveau = int(m.group(1))
        return Action("volume", ("niveau", min(100, niveau)), f"Volume à {min(100, niveau)}.") if niveau <= 100 else None
    if re.fullmatch(r"(?:monte|augmente|remonte) (?:un peu )?(?:le )?(?:volume|son)(?: un peu)?|plus fort|"
                    r"mets? (?:un peu )?plus fort|(?:le )?(?:volume|son) plus fort", t):
        return Action("volume", ("pas", +12), repetable=True)
    if re.fullmatch(r"(?:baisse|diminue|reduis) (?:un peu )?(?:le )?(?:volume|son)(?: un peu)?|moins fort|"
                    r"mets? (?:un peu )?moins fort|(?:le )?(?:volume|son) moins fort", t):
        return Action("volume", ("pas", -12), repetable=True)
    if re.fullmatch(r"(?:mets? )?(?:le )?(?:volume|son) (?:au )?(?:maximum|max)|volume a fond", t):
        return Action("volume", ("niveau", 100), "Volume au maximum.")
    if re.fullmatch(r"(?:mets? )?(?:le )?(?:volume|son) (?:au )?(?:minimum|min)", t):
        return Action("volume", ("niveau", 0), "Volume au minimum.")
    return None


HEURE = re.compile(r"(?:quelle heure (?:est il|il est)|il est quelle heure|l'heure|donne moi l'heure|"
                   r"quelle heure|c'est quelle heure|tu as l'heure|t'as l'heure)")
DATE = re.compile(r"(?:quel jour (?:on est|sommes nous|est on|est ce aujourd'hui)|on est quel jour|"
                  r"quelle est la date|la date|quelle date (?:on est|sommes nous)|on est le combien|"
                  r"c'est quel jour|quel jour est ce)(?: aujourd'hui)?")
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre")


def dire_heure(maintenant: datetime | None = None) -> str:
    n = maintenant or datetime.now()
    if n.minute == 0:
        return f"Il est {n.hour} heures."
    return f"Il est {n.hour} heures {n.minute:02d}." if n.minute >= 10 else f"Il est {n.hour} heures {n.minute}."


def dire_date(maintenant: datetime | None = None) -> str:
    n = maintenant or datetime.now()
    jour = "1er" if n.day == 1 else str(n.day)
    return f"On est {JOURS[n.weekday()]} {jour} {MOIS[n.month - 1]} {n.year}."


REPETE = re.compile(r"(?:encore|encore une fois|encore un peu|un peu plus|de nouveau|a nouveau)")
# Juste après un défilement : le corriger sans Claude (idée de Freefall, MIT). Dépassé : il revient de la moitié.
TROP = re.compile(r"(?:non )?(?:(?:c'est |t'es |tu es )?(?:alle )?(?:un peu )?trop(?: loin| bas| haut)|reviens un peu|un peu moins)")
PLUSIEURS = re.compile(r"encore (?P<n>deux|trois|quatre|cinq|[2-5]) fois")
FOIS = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5}


def _corriger_defilement(t: str, maintenant: float | None) -> Action | None:
    """« Trop loin », « encore deux fois » : seulement si le dernier geste est un défilement tout frais."""
    trop, plusieurs = TROP.fullmatch(t), PLUSIEURS.fullmatch(t)
    dernier = _memoire.action
    if not (trop or plusieurs) or dernier is None or dernier.genre != "defiler" or \
            (maintenant if maintenant is not None else time.monotonic()) - _memoire.quand >= REPETITION_S:
        return None
    pixels = int(dernier.valeur)
    if trop:
        if t.endswith(" bas") and pixels > 0 or t.endswith(" haut") and pixels < 0:
            return None   # « trop bas » après être monté : ce n'est pas ce geste-là, Claude tranchera
        return Action("defiler", -pixels // 2, repetable=True)
    n = FOIS.get(plusieurs["n"]) or int(plusieurs["n"])
    return Action("defiler", pixels * n, repetable=True)


# Ce qui attend un geste de toi sur une page. Rien n'attend : Claude prend la phrase (« qu'est-ce qui m'attend » peut
# aussi parler de l'agenda).
MONTRE_ATTENTE = re.compile(r"(?:(?:montre|affiche|ouvre|amene|emmene)(?: moi)? |(?:aller )?(?:sur|a|au) )?"
                            r"(?:(?:le |la |au )?(?:prochain )?captcha(?: suivant)?|la page qui (?:m'attend|attend|bloque)|"
                            r"la page du mot de passe)")
DIT_ATTENTE = re.compile(r"(?:qu'est ce qui|c'est quoi qui|dis moi ce qui|ce qui) (?:m'attend|bloque|te bloque|vous bloque)|"
                         r"(?:est ce qu'il y a |il y a |y a t il |y a )?(?:des |un )?captchas? (?:en attente|qui (?:m'attend|m'attendent|attend|attendent))")


def reconnaitre(texte: str, maintenant: float | None = None) -> Action | None:
    """L'ordre simple que dit `texte`, ou None si ça doit passer par Claude. Pur : ne fait rien, ne lit rien."""
    t = normaliser(texte)
    if not t:
        return None
    if len(t.split()) > MAX_MOTS:  # trop long pour un ordre seul ; mais peut-être plusieurs ordres à la suite
        return _suite(t, maintenant)
    if REPETE.fullmatch(t):  # « encore » : le dernier geste, s'il est tout frais
        if _memoire.action and _memoire.action.repetable and \
                (maintenant if maintenant is not None else time.monotonic()) - _memoire.quand < REPETITION_S:
            return _memoire.action
        return None
    if corrige := _corriger_defilement(t, maintenant):
        return corrige
    if HEURE.fullmatch(t):
        return Action("heure", None, dire_heure())
    if DATE.fullmatch(t):
        return Action("date", None, dire_date())
    if t in RACCOURCIS:
        touche, mods = RACCOURCIS[t]
        return Action("raccourci", (touche, mods))
    if m := MONTRE_ATTENTE.fullmatch(t):   # un CAPTCHA, son mot de passe : la page passe devant (attente.py)
        return Action("attente", "captcha" if "captcha" in t else "connexion" if "mot de passe" in t else "")
    if DIT_ATTENTE.fullmatch(t):
        return Action("attente", None)
    if ordre := cra.reconnaitre(t):   # son navigateur : split, espaces, « va sur l'onglet Gmail »
        return Action("cra", ordre)
    return _defilement(t) or _volume(t) or _site(t) or _ouvrir(t) or _clic(t) or _suite(t, maintenant)


# « Ouvre Safari, puis descends, puis nouvel onglet » : chaque morceau doit être un ordre simple connu, sinon toute
# la phrase part chez Claude (tout ou rien : jamais la moitié d'un enchaînement qui aurait un sens à part).
# Pas de simple « et » : « ouvre Safari et Chrome » n'est pas deux ordres, et « et » coupe trop de phrases.
SEPARATEUR = re.compile(r"\b(?:et puis|et ensuite|et apres|puis|ensuite|apres ca)\b")
ETAPES_MAX = 5
MOTS_SUITE_MAX = 22
PAUSE_OUVRIR_S = 0.7   # le temps qu'une app s'ouvre avant le geste suivant
PAUSE_GESTE_S = 0.15   # le temps que la fenêtre réagisse


def _suite(t: str, maintenant: float | None) -> Action | None:
    morceaux = [m.strip() for m in SEPARATEUR.split(t)]
    if not 2 <= len(morceaux) <= ETAPES_MAX or any(not m for m in morceaux) or len(t.split()) > MOTS_SUITE_MAX:
        return None
    etapes = []
    for m in morceaux:
        if REPETE.fullmatch(normaliser(m)):  # « encore » n'a de sens qu'après un geste vu, pas au milieu d'une suite
            return None
        a = reconnaitre(m, maintenant)
        if a is None or a.genre == "suite":
            return None
        etapes.append(a)
    return Action("suite", tuple(etapes))


def demande(texte: str) -> Action | None:
    """Comme `reconnaitre`, mais seulement si le réglage est actif."""
    from . import config
    return reconnaitre(texte) if config.INSTANTANE else None


# ──────────────────────────────── gestes ─────────────────────────────────

_cg = None


def _quartz():
    """CoreGraphics, avec les types des fonctions utilisées (sans eux, ctypes tronque les pointeurs : plantage)."""
    global _cg
    if _cg is None:
        cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
        p = ctypes.c_void_p
        cg.CGEventCreateKeyboardEvent.argtypes = [p, ctypes.c_uint16, ctypes.c_bool]
        cg.CGEventCreateKeyboardEvent.restype = p
        cg.CGEventSetFlags.argtypes = [p, ctypes.c_uint64]
        cg.CGEventSetFlags.restype = None
        cg.CGEventPost.argtypes = [ctypes.c_uint32, p]
        cg.CGEventPost.restype = None
        # La version non variadique : la forme à arguments variables se passe mal avec ctypes sur Apple Silicon.
        cg.CGEventCreateScrollWheelEvent2.argtypes = [p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_int32,
                                                      ctypes.c_int32, ctypes.c_int32]
        cg.CGEventCreateScrollWheelEvent2.restype = p
        cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        cf.CFRelease.argtypes = [p]
        _cg = (cg, cf)
    return _cg


def _defiler(pixels: int) -> bool:
    cg, cf = _quartz()
    e = cg.CGEventCreateScrollWheelEvent2(None, 0, 1, int(pixels), 0, 0)  # 0 = en pixels
    if not e:
        return False
    cg.CGEventPost(0, e)  # kCGHIDEventTap : la fenêtre sous le pointeur, comme une molette
    cf.CFRelease(e)
    return True


def _raccourci(touche: int, modificateurs: int) -> bool:
    cg, cf = _quartz()
    for bas in (True, False):
        e = cg.CGEventCreateKeyboardEvent(None, touche, bas)
        if not e:
            return False
        if modificateurs:
            cg.CGEventSetFlags(e, modificateurs)
        cg.CGEventPost(0, e)
        cf.CFRelease(e)
    return True


def _ouvrir_app_args(commande: list[str]) -> bool:
    try:
        return subprocess.run(commande, capture_output=True, timeout=8).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _ouvrir_app(nom: str) -> bool:
    return _ouvrir_app_args(["open", "-a", nom])


def _osascript(script: str) -> str | None:
    try:
        r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def _volume_regler(valeur: tuple[str, int]) -> str | None:
    """Règle le volume ; rend ce qu'il dit (« Volume à 60. »), ou None si macOS n'a pas répondu."""
    genre, n = valeur
    if genre == "niveau":
        return f"Volume à {n}." if _osascript(f"set volume output volume {n}") is not None else None
    actuel = _osascript("output volume of (get volume settings)")
    if actuel is None or not actuel.isdigit():
        return None
    cible = max(0, min(100, int(actuel) + n))
    return "" if _osascript(f"set volume output volume {cible}") is not None else None


PATIENCE_CLIC_S = 1.5        # le temps de voir le mot apparaître à l'écran (seul)
PATIENCE_CLIC_SUITE_S = 3.0  # après « va sur YouTube puis… » : la page doit d'abord se charger


def _cliquer_ici() -> bool:
    """Un clic là où est la souris (« clique là ») : rien à chercher, rien à lire. Pas dans une app où un geste
    compte (Messages, un terminal…) : Claude reprend la phrase, avec ses vérifications."""
    from . import permissions, vision
    if (ou := vision.souris()) is None or permissions.clic_rapide_interdit(vision.app_au_point(*ou)):
        return False
    return vision.cliquer(*ou)


def engage(texte: str) -> bool:
    """Le texte d'un bouton engage-t-il quelque chose (envoi, paiement, suppression…) ?"""
    return bool(IRREVERSIBLE.search(normaliser(texte)))


def _cliquer(cible: str, depuis: float | None, patience: float) -> bool:
    from . import permissions, vision
    try:
        return vision.cliquer_sur(cible, depuis=depuis, patience=patience, interdit=engage,
                                  app_interdite=permissions.clic_rapide_interdit) is not None
    except vision.Refuse:  # « Continuer et payer », ou dans Messages : Claude reprend, avec ses vérifications
        return False


def executer(action: Action, depuis: float | None = None) -> str | None:
    """Fait le geste. Rend ce qu'il doit dire à voix haute (« » : rien), ou None si ça n'a pas marché
    (Claude prend alors la phrase, comme s'il n'y avait pas de chemin court). `depuis` (time.time()) : pour un clic
    dans un enchaînement, ne chercher le mot que sur une image prise après ce moment."""
    if action.genre == "suite":
        return _executer_suite(action.valeur)
    try:
        if action.genre in {"heure", "date"}:
            fait = True
        elif action.genre == "defiler":
            fait = _defiler(int(action.valeur))
        elif action.genre == "raccourci":
            fait = _raccourci(*action.valeur)
        elif action.genre == "ouvrir":
            fait = _ouvrir_app(str(action.valeur))
        elif action.genre == "site":
            fait = _ouvrir_site(str(action.valeur))
        elif action.genre == "clic":
            fait = _cliquer(str(action.valeur), depuis, PATIENCE_CLIC_SUITE_S if depuis else PATIENCE_CLIC_S)
        elif action.genre == "clic_ici":
            fait = _cliquer_ici()
        elif action.genre == "attente":
            from . import attente
            return attente.dire_attentes() if action.valeur is None else asyncio.run(attente.montrer(str(action.valeur)))
        elif action.genre == "cra":
            fait = cra.executer(action.valeur) is not None
        elif action.genre == "volume":
            dit = _volume_regler(action.valeur)
            if dit is None:
                return None
            _memoire.action, _memoire.quand = (action if action.repetable else None), time.monotonic()
            return dit
        else:
            return None
    except Exception:  # un geste raté ne doit jamais couper la conversation
        return None
    if not fait:
        return None
    _memoire.action, _memoire.quand = (action if action.repetable else None), time.monotonic()
    return action.dire


def _executer_suite(etapes: tuple[Action, ...]) -> str | None:
    """Fait les étapes l'une après l'autre. Si une rate, on s'arrête là (jamais d'étape suivante sur une base
    inconnue) : None si rien n'a été fait (Claude prend toute la phrase), sinon il dit où il s'est arrêté."""
    from . import vision
    dits = []
    ici = None          # où était le pointeur après sa dernière étape
    depuis = None       # après une ouverture : un clic attend une image prise après la pause
    for i, etape in enumerate(etapes):
        if i and vision.a_bouge(ici):  # tu as pris la souris : tu as la priorité, il s'arrête là
            return " ".join(dits + ["Je te laisse la main."])
        dit = executer(etape, depuis)
        if dit is None:
            if i == 0:
                return None
            return " ".join(dits + [f"Je me suis arrêté à l'étape {i + 1} : ça n'a pas marché."])
        if dit:
            dits.append(dit)
        ici = vision.souris()
        if i < len(etapes) - 1:
            time.sleep(PAUSE_OUVRIR_S if etape.genre in {"ouvrir", "site"} else PAUSE_GESTE_S)
            depuis = time.time()
    _memoire.action = None  # « encore » après une suite : ambigu, donc rien
    return " ".join(dits)
