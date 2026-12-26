"""Ce qui n'est qu'à toi : l'écran verrouillé, ton mot de passe ou Touch ID, une demande à approuver sur ton
téléphone, une autorisation de macOS à allumer, un CAPTCHA ou ton mot de passe sur une page de ton navigateur.

Steve ne fait jamais ces gestes à ta place (il ne contourne ni le verrouillage, ni Touch ID, ni une approbation),
mais il ne reste plus bloqué en silence : attendre_ton_geste te prévient (une notification sur le Mac, et ton
iPhone si tu n'es pas devant), regarde lui-même quand c'est fait (le Mac déverrouillé, la fenêtre du mot de passe
fermée, l'interrupteur allumé dans Réglages, le CAPTCHA coché ou la page passée à la suite) et reprend tout seul,
sans que tu aies à dire « c'est bon ».

La phrase qui te prévient est écrite ici, mot pour mot : Claude choisit le geste (et le site pour une approbation
sur ton téléphone), jamais le texte. Rien de ce qu'il a lu sur une page ne passe par ce canal que tu crois.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import plistlib
import re
import time
from typing import Any, Awaitable, Callable

from claude_agent_sdk import tool

from . import chrome, config, cra

# Remplaçables dans les tests : lancer une commande (rend le code et la sortie brute), attendre un moment.
async def _lancer_vrai(*cmd: str, delai: float = 5) -> tuple[int, bytes]:
    try:
        proc = await asyncio.create_subprocess_exec(*cmd, stdin=asyncio.subprocess.DEVNULL,
                                                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
    except OSError:
        return 1, b""
    try:
        sortie, _ = await asyncio.wait_for(proc.communicate(), delai)
    except asyncio.TimeoutError:
        proc.kill()
        return 1, b""
    return proc.returncode or 0, sortie or b""

LANCER: Callable[..., Awaitable[tuple[int, bytes]]] = _lancer_vrai
ATTENDRE: Callable[[float], Awaitable[Any]] = asyncio.sleep
# Envoyer un mot sur ton iPhone (là où tu lui as écrit en dernier) : branché par __main__ quand iMessage ou WhatsApp
# est relié ; rend True si c'est parti.
AU_LOIN: Callable[[str], Awaitable[bool]] | None = None

VOLETS_ATTENDUS = ("disque", "accessibilite", "ecran", "clavier")   # ceux dont le Mac dit lui-même s'ils sont allumés
_FENETRES_MOT_DE_PASSE = ("SecurityAgent", "coreautha")   # la fenêtre du mot de passe du Mac, celle de Touch ID
_DERNIER: dict[str, float] = {}   # quand il t'a prévenu, par geste : jamais deux fois en ATTENTE_RAPPEL_S
_LOIN = {"iMessage", "WhatsApp", "téléphone"}   # une demande venue de ton iPhone : tu n'es pas devant le Mac
_DEMANDE = {"origine": "", "quand": -1e9}   # d'où venait ta dernière demande (brain.py), et quand
_DEMANDE_S = 600   # elle dit encore où tu es pendant 10 min

PHRASES = {
    "deverrouiller": "Déverrouille ton Mac (Touch ID ou mot de passe), je reprends tout seul.",
    "mot_de_passe": "Mot de passe ou Touch ID : c'est à toi, je reprends ensuite.",
    "autorisation": "Il me manque l'autorisation « {volet} » de macOS : je t'ai ouvert Réglages Système, allume "
                    "l'interrupteur « Jervis ». Je reprends tout seul.",
    "telephone": "{site} te demande sur ton téléphone si c'est bien toi : approuve la demande, je reprends ensuite.",
    "captcha": "Un CAPTCHA t'attend sur {site} dans {navigateur} : fais-le, je reprends tout seul dès qu'il est passé.",
    "connexion": "{site} te demande ton mot de passe dans {navigateur} : tape-le toi-même (ou ton gestionnaire de mots de "
                 "passe), je reprends dès que tu es connecté.",
    "page": "{site} attend un geste de toi dans {navigateur} : fais-le, je reprends tout seul dès que la page change.",
}
SUR_LA_PAGE = ("telephone", "captcha", "connexion", "page")   # ceux qu'il guette dans ton navigateur


def phrase(geste: str, site: str) -> str:
    """La phrase d'un geste sur une page, avec le vrai nom de ton navigateur (Chrome, Cra…)."""
    return PHRASES[geste].format(site=site, navigateur=chrome.nom())


def _texte(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}]}


def _erreur(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}], "is_error": True}


# --- Ce que le Mac dit de lui -----------------------------------------------------------------------------

def verrouille_dans(plist: bytes) -> bool | None:
    """La racine d'ioreg (ioreg -n Root -d1 -a) dit-elle l'écran verrouillé ? None si elle ne le dit pas."""
    try:
        racine = plistlib.loads(plist)
    except Exception:
        return None
    if not isinstance(racine, dict):
        return None
    if isinstance(racine.get("IOConsoleLocked"), bool):
        return racine["IOConsoleLocked"]
    sessions = racine.get("IOConsoleUsers")
    if isinstance(sessions, list):
        for s in sessions:
            if isinstance(s, dict) and s.get("kCGSSessionOnConsoleKey"):
                return bool(s.get("CGSSessionScreenIsLocked", False))
    return None


async def ecran_verrouille() -> bool:
    """Le Mac est-il verrouillé (écran de connexion, économiseur avec mot de passe) ? Dans le doute : non."""
    code, sortie = await LANCER("/usr/sbin/ioreg", "-n", "Root", "-d1", "-a")
    return bool(not code and verrouille_dans(sortie))


_VU = {"quand": -1e9, "verrouille": False}   # le dernier coup d'œil (le garde des gestes en fait beaucoup)


async def verrouille_recent(secondes: float = 2.0) -> bool:
    """ecran_verrouille, regardé au plus une fois toutes les `secondes` (pour le garde des gestes à l'écran)."""
    if time.monotonic() - _VU["quand"] > secondes:
        _VU.update(verrouille=await ecran_verrouille(), quand=time.monotonic())
    return bool(_VU["verrouille"])


# Ce que le gardien répond à un geste à l'écran (Peekaboo) sur un Mac verrouillé : un clic ou un texte tapé irait sur
# l'écran de verrouillage, jamais dans l'app voulue.
GESTES_VERROUILLE = ("Le Mac est verrouillé : aucun geste à l'écran (un clic ou un texte tapé irait sur l'écran de "
                     "verrouillage, et tu ne vois rien). Presque tout le reste marche : le shell et ses fichiers, Mail, "
                     "Messages, Agenda, Rappels, Notes par AppleScript, tes outils (envoyer_imessage, ses mails…), "
                     "ton navigateur invisible, tes agents de fond. Passe par là ; s'il te faut vraiment l'écran, "
                     "attendre_ton_geste avec geste = « deverrouiller ».")


async def inactif_depuis() -> float | None:
    """Depuis combien de secondes tu n'as touché ni le clavier ni la souris (None : le Mac ne le dit pas)."""
    code, sortie = await LANCER("/usr/sbin/ioreg", "-c", "IOHIDSystem", "-d", "4")
    m = re.search(rb'"HIDIdleTime" = (\d+)', sortie or b"")
    return int(m.group(1)) / 1e9 if not code and m else None


def demande_de(origine: str) -> None:
    """Brain : d'où vient ta demande (« voix », « écrit », « iMessage », « WhatsApp », « téléphone »)."""
    _DEMANDE.update(origine=origine, quand=time.monotonic())


async def absent() -> bool:
    """Tu n'es pas devant le Mac : ta dernière demande vient de ton iPhone, ou (sans demande récente à voix haute)
    le Mac est verrouillé, ou ni clavier ni souris depuis PRESENT_S. Dans le doute : présent."""
    if time.monotonic() - _DEMANDE["quand"] < _DEMANDE_S:
        if _DEMANDE["origine"] in _LOIN:
            return True
        if _DEMANDE["origine"] == "voix":   # tu viens de lui parler : tu es là, même sans toucher au clavier
            return False
    if await ecran_verrouille():
        return True
    inactif = await inactif_depuis()
    return inactif is not None and inactif >= config.PRESENT_S


async def fenetre_mot_de_passe() -> bool:
    """Une fenêtre de mot de passe du Mac ou de Touch ID est-elle ouverte ? (ces programmes ne tournent que là)"""
    for nom in _FENETRES_MOT_DE_PASSE:
        code, _ = await LANCER("/usr/bin/pgrep", "-x", nom)
        if code == 0:
            return True
    return False


async def _notifier(texte: str) -> None:
    script = "on run argv\ndisplay notification (item 2 of argv) with title (item 1 of argv)\nend run"
    await LANCER("osascript", "-e", script, config.PRENOM, texte[:220])


async def prevenir(texte: str, cle: str) -> str:
    """Te prévenir (texte écrit par le code) : une notification, et ton iPhone si tu n'es pas devant le Mac.
    Jamais deux fois le même geste en ATTENTE_RAPPEL_S. Rend où c'est parti, pour Claude."""
    maintenant = time.monotonic()
    if maintenant - _DERNIER.get(cle, -1e9) < config.ATTENTE_RAPPEL_S:
        return "il est déjà prévenu"
    _DERNIER[cle] = maintenant
    await _notifier(texte)
    if AU_LOIN is not None and await absent():
        try:
            if await AU_LOIN(f"🔔 {texte}"):
                return "prévenu par une notification et sur son iPhone"
        except Exception:
            pass
    return "prévenu par une notification sur le Mac"


async def _jusqu_a(condition: Callable[[], Awaitable[bool]], secondes: float) -> bool:
    """Regarde toutes les ATTENTE_PAS_S secondes, pendant `secondes` au plus : vrai dès que c'est bon."""
    pas = max(config.ATTENTE_PAS_S, 0.5)
    for _ in range(max(1, int(secondes / pas))):
        if await condition():
            return True
        await ATTENDRE(pas)
    return await condition()


def _site(brut: Any) -> str | None:
    """Un vrai nom de domaine, en lettres simples (ni « moi@… », ni xn--), comme attendre_validation."""
    from .comptes import domaine
    texte = str(brut or "")
    site = domaine(texte)
    if not site or "@" in texte or site.startswith("xn--") or ".xn--" in site:
        return None
    return site


def _minutes() -> str:
    m = config.ATTENTE_MAX_S / 60
    return f"{m:.0f} min" if m >= 1 else f"{config.ATTENTE_MAX_S:.0f} s"


# --- Rester éveillé pendant qu'il travaille (JERVIS_RESTER_EVEILLE) ---------------------------------------
# Le Mac se verrouille tout seul quand l'écran s'éteint, faute de clavier ou de souris : en plein travail (ta demande
# depuis l'iPhone, un agent de fond), Steve perdrait l'écran et ses gestes. Réglage choisi par toi : pendant qu'il
# travaille, `caffeinate` garde l'écran allumé (RESTER_EVEILLE_MAX_S au plus, et il meurt avec Steve) ; à la fin, si
# tu n'es pas devant, le Mac se reverrouille aussitôt. Il ne déverrouille jamais : un Mac déjà verrouillé le reste.

async def _eveiller_vrai() -> Any:
    try:
        return await asyncio.create_subprocess_exec(
            "/usr/bin/caffeinate", "-d", "-i", "-t", str(int(config.RESTER_EVEILLE_MAX_S)), "-w", str(os.getpid()),
            stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    except OSError:
        return None

EVEILLER: Callable[[], Awaitable[Any]] = _eveiller_vrai   # remplaçable dans les tests
_EVEIL: dict[str, Any] = {"travaux": 0, "proc": None, "en_route": False}


async def tenir() -> None:
    """Un travail commence (ta demande, un agent de fond) : l'écran reste allumé tant qu'il dure (si tu l'as choisi)."""
    _EVEIL["travaux"] += 1
    try:
        if not config.RESTER_EVEILLE or _EVEIL["proc"] is not None or _EVEIL["en_route"]:
            return
        _EVEIL["en_route"] = True   # deux travaux qui commencent ensemble : un seul caffeinate
        try:
            proc = None if await ecran_verrouille() else await EVEILLER()
        finally:
            _EVEIL["en_route"] = False
        if proc is not None and not _EVEIL["travaux"]:   # tout s'est fini pendant qu'il démarrait
            proc.terminate()
        else:
            _EVEIL["proc"] = proc
    except Exception:
        pass


async def lacher() -> None:
    """Un travail finit : au dernier, l'écran peut de nouveau s'éteindre, et le Mac se reverrouille si tu es loin."""
    _EVEIL["travaux"] = max(0, _EVEIL["travaux"] - 1)
    if _EVEIL["travaux"] or _EVEIL["proc"] is None:
        return
    proc, _EVEIL["proc"] = _EVEIL["proc"], None
    try:
        with contextlib.suppress(ProcessLookupError):
            proc.terminate()
        if config.REVERROUILLER and await absent():   # il l'a tenu ouvert pour travailler : il le referme
            await LANCER("/usr/bin/pmset", "displaysleepnow")
    except Exception:
        pass


# --- L'outil ----------------------------------------------------------------------------------------------

async def _deverrouiller() -> dict[str, Any]:
    if not await ecran_verrouille():
        return _texte("Le Mac n'est pas verrouillé : reprends (regarde de nouveau l'écran si besoin).")
    phrase = PHRASES["deverrouiller"]
    if config.DEVERROUILLER:   # loin du Mac : ta page sur ton téléphone tape ton mot de passe (jervis/deverrou.py)
        phrase += f" De loin : ta page {config.PRENOM} sur ton téléphone, Ton Mac → Déverrouiller."
    ou = await prevenir(phrase, "deverrouiller")

    async def ouvert() -> bool:
        return not await ecran_verrouille()
    if await _jusqu_a(ouvert, config.ATTENTE_MAX_S):
        return _texte(f"({ou}) Il a déverrouillé le Mac : reprends où tu en étais.")
    return _texte(f"({ou}) Toujours verrouillé après {_minutes()}. Ne réessaie pas en boucle : fais tout ce qui "
                  "marche sans voir l'écran (ses fichiers, ses mails, ses messages, le web, ton navigateur sans "
                  "fenêtre) et dis-lui ce qui attend son retour devant le Mac.")


async def _mot_de_passe() -> dict[str, Any]:
    ou = await prevenir(PHRASES["mot_de_passe"], "mot_de_passe")
    if not await _jusqu_a(fenetre_mot_de_passe, 20):
        return _texte(f"({ou}) Aucune fenêtre de mot de passe ni de Touch ID n'est ouverte (déjà validée, ou pas "
                      "encore venue) : regarde où en est ce que tu faisais.")

    async def fermee() -> bool:
        return not await fenetre_mot_de_passe()
    if await _jusqu_a(fermee, config.ATTENTE_MAX_S):
        return _texte(f"({ou}) La fenêtre s'est fermée : il a validé (ou annulé). Regarde le résultat et reprends.")
    return _texte(f"({ou}) La fenêtre attend toujours après {_minutes()} : laisse-la, il la verra en revenant. "
                  "Ne tape jamais son mot de passe, ne la ferme pas à sa place.")


async def _autorisation(volet: str) -> dict[str, Any]:
    from . import outils   # ici seulement : outils.py importe ce module
    if volet in {"automatisation", "contacts"}:
        return _erreur("Pour piloter une app ou lire Contacts, macOS montre sa propre fenêtre : appelle "
                       "verifier_autorisations (il la fait venir), puis attendre_validation avec geste = « macos ».")
    if volet not in VOLETS_ATTENDUS:
        return _erreur("`volet` = « disque », « accessibilite », « ecran » ou « clavier ».")
    nom = outils.VOLETS[volet][1]

    async def allume() -> bool:
        try:
            return volet not in await asyncio.to_thread(outils.autorisations_manquantes)
        except Exception:
            return False
    if await allume():
        return _texte(f"« {nom} » est déjà allumé : reprends.")
    await LANCER("open", outils._REGLAGES + outils.VOLETS[volet][0])
    ou = await prevenir(PHRASES["autorisation"].format(volet=nom), f"autorisation-{volet}")
    if await _jusqu_a(allume, config.ATTENTE_MAX_S):
        return _texte(f"({ou}) Il a allumé « {nom} » : reprends où tu en étais.")
    relance = (" Pour l'écran, macOS ne le donne souvent qu'après une relance de Steve : s'il dit l'avoir allumé, "
               "dis-lui de te relancer (quitter puis rouvrir Jervis)." if volet == "ecran" else "")
    return _texte(f"({ou}) « {nom} » n'est toujours pas allumé après {_minutes()}.{relance} Fais ce qui marche sans, "
                  "et dis-lui en une phrase ce qui attend cet interrupteur.")


# --- Une page de son navigateur : un CAPTCHA, son mot de passe sur un site, une approbation, un geste à lui -------
# Le code du Mac regarde son navigateur : l'adresse et le titre de chaque onglet (AppleScript), et ce que montre la
# page devant, lue comme VoiceOver la lit (ax.page_devant). Au début, il met l'onglet du site devant, seulement si tu
# es là et ne touches à rien (_mettre_devant) ; dans la page elle-même, il ne touche à rien. Dès que l'onglet du site
# change d'adresse ou de titre, que le CAPTCHA est coché ou parti, que le champ du mot de passe disparaît, Steve
# reprend : tu n'as plus à dire « c'est bon ». Rien de la page ne remonte à Claude, que la raison.

_ONGLETS = """
if application "Google Chrome" is not running then return ""
tell application "Google Chrome"
  set sortie to ""
  set n to 0
  repeat with w in windows
    set n to n + 1
    set actif to id of active tab of w
    repeat with t in tabs of w
      set marque to "-"
      if n = 1 and (id of t) = actif then set marque to "D"
      set sortie to sortie & (id of t) & tab & marque & tab & (URL of t) & tab & (title of t) & linefeed
    end repeat
  end repeat
  return sortie
end tell
"""
_ALLER = """
on run argv
tell application "Google Chrome"
  repeat with w in windows
    set n to 0
    repeat with t in tabs of w
      set n to n + 1
      if ((id of t) as text) = (item 1 of argv) then
        set active tab index of w to n
        set index of w to 1
        activate
        return "ok"
      end if
    end repeat
  end repeat
end tell
return "absent"
end run
"""
# Un CAPTCHA à l'écran : reCAPTCHA, hCaptcha, Cloudflare (Turnstile ou la page « vérifiez que vous êtes humain »),
# Arkose. Puis passé : la case cochée, ou le mot du site qui le dit.
_CAPTCHA = re.compile(r"captcha|pas un robot|not a robot|v[ée]rifi\w* que vous [êe]tes (?:un )?humain|"
                      r"verify (?:that )?you(?: are|'re) (?:a )?human|confirm you(?: are|'re) human|"
                      r"security challenge|d[ée]fi de s[ée]curit[ée]|human verification|v[ée]rification humaine|"
                      r"arkose|funcaptcha", re.IGNORECASE)
_CAPTCHA_PASSE = re.compile(r"you are verified|vous [êe]tes valid[ée]|v[ée]rification r[ée]ussie|"
                            r"verification (?:successful|complete)|^success!?$|^op[ée]ration r[ée]ussie",
                            re.IGNORECASE)
_COMPTEUR = re.compile(r"^\(\d+\+?\)\s*")   # « (3) LinkedIn » : une notification ne change pas la page
# Depuis quand il guette ce geste sur ce site ({"captcha-reddit.com": quand}). Un CAPTCHA, une connexion peuvent
# prendre plus d'ATTENTE_MAX_S : Claude rappelle l'outil sans rien te demander, et il continue de guetter sans te
# prévenir une deuxième fois, jusqu'à ATTENTE_GESTE_TOTAL_S en tout. Ensuite seulement, il te dit ce qui attend.
_DEBUTS: dict[str, float] = {}
# Ce qui t'attend en ce moment, tous agents confondus : {"captcha-reddit.com": (geste, site, jusqu'à quand le dire)}.
# Entre deux rappels de l'outil, l'attente reste dans la liste SUITE_S, le temps que Claude rappelle.
_ACTIFS: dict[str, tuple[str, str, float]] = {}
SUITE_S = 60
CALME_S = 3   # tu tapes ou tu cliques : il ne change pas l'onglet sous tes doigts
# Ce qui t'attend ailleurs que dans ton navigateur (la fenêtre d'un agent, navigateur_visible.py) : comment la montrer.
DEVANT: dict[str, Callable[[], Awaitable[bool]]] = {}
_MONTRE = {"cle": ""}   # le dernier montré : « montre-moi le CAPTCHA » encore une fois passe au suivant
_A_DIRE = {"captcha": "un CAPTCHA sur {site}", "connexion": "ton mot de passe sur {site}",
           "telephone": "une approbation sur ton téléphone pour {site}", "page": "un geste de toi sur {site}"}


def _lire_page_vraie() -> list[tuple[str, str, str, int | None]] | None:
    from . import ax
    try:
        return ax.page_devant(chrome.app())
    except Exception:
        return None

LIRE_PAGE: Callable[[], list[tuple[str, str, str, int | None]] | None] = _lire_page_vraie   # remplaçable


async def onglets() -> dict[str, tuple[bool, str, str]] | None:
    """{id: (devant ?, adresse, titre)} des onglets de son navigateur ; None s'il ne répond pas."""
    if cra.est_le_sien():   # tous ses espaces, pas seulement celui qu'il regarde
        try:
            return {o.id: (o.devant, o.url, o.titre) for o in await asyncio.to_thread(cra.onglets)}
        except cra.Rate:
            return None
    code, sortie = await LANCER("osascript", "-e", chrome.script(_ONGLETS), delai=6)
    if code:
        return None
    vus = {}
    for ligne in sortie.decode("utf-8", "replace").splitlines():
        morceaux = ligne.split("\t", 3)
        if len(morceaux) == 4:
            vus[morceaux[0]] = (morceaux[1] == "D", morceaux[2], morceaux[3])
    return vus


def etat_page(elements: list[tuple[str, str, str, int | None]] | None) -> dict[str, bool]:
    """Ce que la page montre : un CAPTCHA (et s'il est passé), un champ de mot de passe."""
    captcha = passe = mot_de_passe = False
    for role, sous_role, texte, valeur in elements or ():
        mot_de_passe = mot_de_passe or sous_role == "AXSecureTextField"
        if _CAPTCHA.search(texte):
            captcha = True
            passe = passe or (role == "AXCheckBox" and valeur == 1)
        elif _CAPTCHA_PASSE.search(texte):
            passe = True
    return {"captcha": captcha, "passe": captcha and passe, "mot_de_passe": mot_de_passe}


def _du_site(url: str, site: str) -> bool:
    from .comptes import hote
    h = hote(url) or ""
    return h == site or h.endswith("." + site)


def _meme(url: str, titre: str, url2: str, titre2: str) -> bool:
    return url.split("#", 1)[0] == url2.split("#", 1)[0] and _COMPTEUR.sub("", titre) == _COMPTEUR.sub("", titre2)


async def _aller(onglet: str) -> bool:
    if cra.est_le_sien():
        try:
            return await asyncio.to_thread(cra._osascript, cra._ALLER, onglet) == "ok"
        except cra.Rate:
            return False
    code, sortie = await LANCER("osascript", "-e", chrome.script(_ALLER), onglet, delai=6)
    return not code and sortie.strip() == b"ok"


async def _mettre_devant(site: str, vus: dict[str, tuple[bool, str, str]]) -> bool:
    """L'onglet du site passe devant, pour que tu n'aies que le geste à faire. Rien si tu n'es pas là, si tu es en train
    de taper ou de cliquer, si un onglet du site est déjà devant, ou s'il y en a plusieurs (lequel ?)."""
    du_site = [(i, v[0]) for i, v in vus.items() if _du_site(v[1], site)]
    if len(du_site) != 1 or du_site[0][1] or await absent():
        return False
    inactif = await inactif_depuis()
    return inactif is not None and inactif >= CALME_S and await _aller(du_site[0][0])


def en_attente() -> list[tuple[str, str, str]]:
    """[(clé, geste, site)] de ce qui attend un geste de toi sur une page, du plus ancien au plus récent."""
    maintenant = time.monotonic()
    return [(c, geste, site) for c, (geste, site, fin) in list(_ACTIFS.items()) if maintenant < fin]


def dire_attentes() -> str | None:
    """« Qu'est-ce qui m'attend ? » : la réponse, ou None si rien n'attend sur une page (Claude répond alors)."""
    dits = [_A_DIRE[geste].format(site=site) for _c, geste, site in en_attente()]
    if not dits:
        return None
    liste = dits[0] if len(dits) == 1 else f"{', '.join(dits[:-1])} et {dits[-1]}"
    return f"{liste[0].upper()}{liste[1:]}."


async def montrer(geste: str = "") -> str | None:
    """« Montre-moi le CAPTCHA » : l'onglet qui t'attend passe devant ; redit, le suivant. "" : c'est fait, ça se voit.
    None : rien n'attend, ou l'onglet est introuvable."""
    attendus = [(c, site) for c, g, site in en_attente() if g != "telephone" and geste in ("", g)]
    if not attendus:
        return None
    rang = next((n + 1 for n, (c, _s) in enumerate(attendus) if c == _MONTRE["cle"]), 0)
    vus = await onglets() or {}
    for c, site in attendus[rang:] + attendus[:rang]:
        if c in DEVANT:
            if await DEVANT[c]():
                _MONTRE["cle"] = c
                return ""
            continue
        du_site = sorted((not v[0], i) for i, v in vus.items() if _du_site(v[1], site))   # celui de devant d'abord
        if du_site and await _aller(du_site[0][1]):
            _MONTRE["cle"] = c
            return ""
    return None


async def _sur_la_page(geste: str, brut: Any) -> dict[str, Any]:
    site = _site(brut)
    if site is None:
        return _erreur("`site` = le domaine de la page qui attend son geste (« reddit.com »).")
    cle = f"{geste}-{site}"
    _ACTIFS[cle] = (geste, site, float("inf"))
    try:
        return await _guetter(geste, site)
    finally:   # finie (plus dans _DEBUTS) ou coupée : elle quitte la liste ; à rappeler : elle y reste un moment
        if cle in _DEBUTS:
            _ACTIFS[cle] = (geste, site, time.monotonic() + SUITE_S)
        else:
            _ACTIFS.pop(cle, None)


async def _guetter(geste: str, site: str) -> dict[str, Any]:
    cle, maintenant = f"{geste}-{site}", time.monotonic()
    premiere = maintenant - _DEBUTS.get(cle, -1e9) >= config.ATTENTE_GESTE_TOTAL_S
    if not premiere:
        ou = "il est déjà prévenu"   # la suite de la même attente : pas une deuxième notification
    else:
        _DEBUTS[cle] = maintenant
        ou = await prevenir(phrase(geste, site), cle)

    def encore(vu: str) -> str:
        """Rien n'a bougé : il rappelle l'outil en silence, ou (au bout d'ATTENTE_GESTE_TOTAL_S) il le lui dit."""
        if time.monotonic() - _DEBUTS.get(cle, 0) < config.ATTENTE_GESTE_TOTAL_S:
            return (f"({ou}) {vu} Il est sans doute encore en train : rappelle tout de suite attendre_ton_geste "
                    f"(geste = « {geste} », site = « {site} »), sans rien lui dire ni lui demander de confirmer, "
                    "et reprends dès qu'il te rend la main. Ne contourne rien (ni CAPTCHA, ni mot de passe, ni "
                    "approbation).")
        _DEBUTS.pop(cle, None)
        return (f"({ou}) {vu} Ça fait {config.ATTENTE_GESTE_TOTAL_S / 60:.0f} min : dis-lui en une phrase ce qui "
                "attend son geste, puis fais le reste. Ne contourne rien (ni CAPTCHA, ni mot de passe, ni "
                "approbation).")

    depart = await onglets() or {}
    suivis = {i: v for i, v in depart.items() if _du_site(v[1], site)} or {i: v for i, v in depart.items() if v[0]}
    if premiere and geste != "telephone":
        await _mettre_devant(site, depart)
    if not suivis:   # pas de navigateur à regarder : il laisse le temps du geste, puis Claude regarde
        await ATTENDRE(config.ATTENTE_TELEPHONE_S)
        return _texte(encore(f"Je ne vois pas son navigateur : j'ai attendu {config.ATTENTE_TELEPHONE_S:.0f} s. "
                             "Regarde la page : si c'est passé, reprends ; sinon"))
    vu, raison = {"bloque": False}, [""]

    async def fait() -> bool:
        maintenant = await onglets()
        if maintenant is None:
            return False
        for i, (_devant, url, titre) in suivis.items():
            if i not in maintenant:
                raison[0] = "L'onglet s'est fermé"
                return True
            if not _meme(url, titre, maintenant[i][1], maintenant[i][2]):
                raison[0] = "La page est passée à la suite"
                return True
        devant = next((i for i, v in maintenant.items() if v[0]), None)
        if geste not in ("captcha", "connexion") or devant not in suivis:
            return False
        etat = etat_page(await asyncio.to_thread(LIRE_PAGE))
        if geste == "captcha" and etat["passe"]:
            raison[0] = "Le CAPTCHA est passé"
            return True
        bloque = etat["captcha"] if geste == "captcha" else etat["mot_de_passe"]
        if bloque:
            vu["bloque"] = True
        elif vu["bloque"]:   # il était là, il est parti
            raison[0] = "Le CAPTCHA est parti" if geste == "captcha" else "Le champ du mot de passe est parti"
            return True
        return False

    if await _jusqu_a(fait, config.ATTENTE_MAX_S):
        _DEBUTS.pop(cle, None)
        return _texte(f"({ou}) {raison[0]} : c'est fait de son côté. Regarde la page et reprends où tu en étais, sans "
                      "lui demander. Si c'est encore bloqué, rappelle attendre_ton_geste, sans lui demander de "
                      "confirmer.")
    return _texte(encore(f"Rien n'a encore bougé sur {site} en {_minutes()}."))


@tool("attendre_ton_geste", "Un geste que lui seul peut faire te bloque, et tu veux reprendre tout seul dès qu'il "
      "est fait : `geste` = « deverrouiller » (le Mac est verrouillé et tu dois voir l'écran), « mot_de_passe » (une "
      "fenêtre du Mac demande son mot de passe ou Touch ID), « autorisation » (il manque une autorisation macOS ; "
      "`volet` = « disque », « accessibilite », « ecran » ou « clavier » : Réglages s'ouvre à la bonne page), "
      "« telephone » (un site attend qu'il approuve la connexion sur son téléphone), « captcha » (un CAPTCHA dans "
      "son navigateur, après signaler_captcha), « connexion » (un site y demande SON mot de passe, que "
      "le remplissage automatique ne propose pas), « page » (un autre geste à lui sur une page de son navigateur) ; "
      "pour ces quatre, `site` = le domaine de la page. Il est prévenu (notification, et son iPhone s'il n'est pas "
      "devant le Mac) par une phrase écrite pour toi, et tu reprends tout seul dès que c'est fait (la page change, "
      "le CAPTCHA est coché, le champ du mot de passe disparaît) : n'attends pas qu'il dise « c'est bon ». Jamais "
      "pour contourner : tu ne tapes jamais son mot de passe, ne résous jamais un CAPTCHA, ne valides jamais Touch "
      "ID ni une approbation à sa place.",
      {"type": "object",
       "properties": {"geste": {"type": "string", "enum": sorted(PHRASES)},
                      "volet": {"type": "string", "enum": [*VOLETS_ATTENDUS, "automatisation", "contacts"]},
                      "site": {"type": "string"}},
       "required": ["geste"]})
async def attendre_ton_geste(args: dict[str, Any]) -> dict[str, Any]:
    geste = str(args.get("geste") or "").strip().lower()
    if geste == "deverrouiller":
        return await _deverrouiller()
    if geste == "mot_de_passe":
        return await _mot_de_passe()
    if geste == "autorisation":
        return await _autorisation(str(args.get("volet") or "").strip().lower())
    if geste in SUR_LA_PAGE:
        return await _sur_la_page(geste, args.get("site"))
    return _erreur("`geste` = « deverrouiller », « mot_de_passe », « autorisation », « telephone », « captcha », "
                   "« connexion » ou « page ».")


CONSIGNE = """
Ce qui n'est qu'à lui (tu ne le fais jamais à sa place, mais tu ne restes pas bloqué en silence) :
- Le Mac verrouillé : regarder_ecran te le dit, et tes gestes à l'écran (mcp__mac__) sont refusés. Presque tout le
  reste marche : le shell et ses fichiers, Mail, Messages, Agenda, Rappels, Notes par AppleScript, tes outils
  (envoyer_imessage, ses mails…), ton navigateur invisible, tes agents de fond. Fais tout par là, sans le lui
  demander ; s'il te faut vraiment l'écran, attendre_ton_geste « deverrouiller ».
- Son mot de passe du Mac, Touch ID, Face ID : jamais toi. Une fenêtre les demande → attendre_ton_geste
  « mot_de_passe ». Une connexion à approuver sur son téléphone → attendre_ton_geste « telephone » avec le site.
- Dans son navigateur, un geste à lui te bloque : un CAPTCHA (signaler_captcha, puis attendre_ton_geste « captcha »),
  son mot de passe que le navigateur ne propose pas (« connexion »), un autre geste sur la page (« page ») ; avec le
  site. Le Mac guette la page et tu reprends tout seul dès que c'est fait : ne lui demande pas de te dire « c'est
  bon », et ne t'arrête pas là. Il le fait pendant que tu attends ; dès que l'outil rend la main, enchaîne. Rien
  n'a bougé ? Rappelle attendre_ton_geste en silence (il n'est pas reprévenu) : jamais attendre_validation pour
  ces gestes, il ne doit pas avoir à te confirmer qu'il a fini. Le Mac met lui-même l'onglet devant, et il peut dire
  « montre-moi le CAPTCHA » ou « qu'est-ce qui m'attend ».
- Une autorisation macOS qui manque (disque, accessibilité, écran, clavier) → attendre_ton_geste « autorisation »
  avec le volet : Réglages s'ouvre à la bonne page et tu reprends quand l'interrupteur est allumé.
- Un fait récent (actualité, prix, version d'un logiciel, qui dirige quoi, résultats, lois, horaires) : ce que tu
  sais peut avoir changé. Vérifie-le avec WebSearch ou WebFetch avant de l'affirmer, et dis d'où il vient et de
  quand (« d'après lemonde.fr, ce matin »). Si tu ne peux pas le vérifier, dis-le au lieu de deviner.
"""


def consigne() -> str:
    return CONSIGNE
