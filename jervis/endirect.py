"""« Regarde avec moi » : une conversation en direct avec Gemini Live, qui voit ton écran en continu.

Claude ne prend pas de vidéo : il voit une image quand tu lui parles (vision.py), pas entre deux phrases. Gemini
Live, lui, est fait pour le direct : il t'entend en continu, reçoit l'écran à peu près une image par seconde, te
répond de sa voix dès que ta phrase s'arrête et peut te couper ou se laisser couper, comme au téléphone ; après
chacun de ses gestes, l'image du résultat lui part tout de suite. C'est l'idée de Skydive (OpenAI),
refaite pour Steve avec ce qu'il a déjà :

    ton micro ─► anti-écho de Steve ─► Gemini Live ─► sa voix ─► le haut-parleur de Steve
    le regard de Steve (vision.py) ─► une image masquée par seconde (pareille : rien ne part) ─┘
                                                   └─► ses mains : cliquer (un NUMÉRO jaune posé sur l'image),
                                                       touches (cmd+w, espace…), ouvrir_page (dans TON Chrome),
                                                       ecrire (dans le champ cliqué), geste, cliquer_point,
                                                       confier_a_steve (mail, fichiers, tâche longue : Claude reprend)

Les repères (reperes.py, l'idée « Set-of-Mark » de Microsoft) : chaque bouton, lien ou champ visible reçoit un
numéro dessiné sur l'image. Gemini dit « clique sur le 12 » au lieu de deviner des coordonnées, et Steve clique au
centre exact du bouton, relu juste avant. Après chaque action réussie, il reçoit l'état réel (ecran_apres : l'app,
la fenêtre, les onglets de Chrome, les repères visibles) : il juge sur des faits, plus sur son « fait ».

« Steve, regarde avec moi » l'ouvre ; « c'est bon », « merci c'est tout », « arrête de regarder » le ferme, et
Steve revient à Claude. Il se ferme aussi tout seul après ENDIRECT_SILENCE_S sans que personne ne parle, et au bout
de ENDIRECT_MAX_MIN minutes.

Ce qui part chez Google : ta voix pendant le direct, et les images de l'écran (les mêmes que pour Claude : longs
numéros et secrets du coffre passés au noir, rien devant un gestionnaire de mots de passe). Rien d'autre : ni le
coffre, ni la mémoire, ni les fichiers. Ses gestes passent par les mêmes garde-fous que les ordres simples
(instantane.py) : pas de clic sur « payer », « envoyer », « supprimer », pas dans Messages ni un terminal, et aucun
geste si personne ne lui a parlé juste avant. Ce qui engage quelque chose, il le confie à Steve, qui te demande ton
oui de vive voix avant de passer la main à Claude.

Payant à l'usage, avec TA clé Gemini (aistudio.google.com) : jamais sur ton abonnement Claude. Ouvre
aistudio.google.com/apikey dans le Chrome de Steve, crée la clé, clique « Copier », puis dis « Steve, range ma clé
Gemini » : elle va dans le Trousseau (jervis-api:googleapis.com). Ou JERVIS_GEMINI_CLE.

Réglages : JERVIS_ENDIRECT (oui/non), JERVIS_ENDIRECT_MODELE, JERVIS_ENDIRECT_VOIX, JERVIS_ENDIRECT_IMAGE (côté
des images, en pixels), JERVIS_ENDIRECT_PAS_S (une image toutes les N s au plus), JERVIS_ENDIRECT_SILENCE_S,
JERVIS_ENDIRECT_MAX_MIN, JERVIS_ENDIRECT_PAUSE_MS (ta pause qui clôt ta phrase), JERVIS_ENDIRECT_TOUT_VOIR (il voit
l'écran même quand personne ne parle), JERVIS_ENDIRECT_APRES_GESTE_S, JERVIS_ENDIRECT_CONFIRMER (ce qu'il confie à Claude attend ton oui de vive voix),
JERVIS_ENDIRECT_REPERES (les numéros jaunes), JERVIS_ENDIRECT_REPERES_MAX, JERVIS_ENDIRECT_REPERES_S (temps de lecture).
Tests : PYTHONPATH=. .venv/bin/python tests/test_endirect.py (et tests/test_reperes.py)
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
import subprocess
import threading
import time
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from . import config

ADRESSE = ("wss://generativelanguage.googleapis.com/ws/"
           "google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent")
SITE_CLE = "googleapis.com"   # la clé rangée dans le Trousseau par ranger_cle_api
TAUX_ENTREE = 16_000          # ce que Gemini attend : PCM 16 bits mono, 16 kHz (le son de Steve, tel quel)
TAUX_SORTIE = 24_000          # ce qu'il rend : PCM 16 bits mono, 24 kHz
TAUX_HP = 48_000              # le haut-parleur de Steve
RAPPEL_S = 20.0               # au moins une image entière toutes les N s, même si rien ne bouge


def _simple(texte: str) -> str:
    t = unicodedata.normalize("NFKD", texte.lower().replace("’", "'"))
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip(" ,.!?…")


# « regarde avec moi », « regarde ça avec moi », « tu peux le regarder avec moi », « on regarde ensemble », « passe en
# direct », et une vidéo à regarder : « regarde la vidéo », « regarde ce live », « tu vois la vidéo en direct ? »
_CHOSE = r"(?:la|le|les|cette|ce|une|un|ma|mon|ta|ton) (?:videos?|live|stream|match|film|page|ecran)"
DEMANDE = re.compile(r"\b(?:regarde|regardes|regarder|regardons|mate|mater|matons)(?:-(?:le|la|les))?"
                     rf"(?: (?:ca|ceci|un peu|l'ecran|{_CHOSE}))? (?:avec moi|ensemble)\b"
                     r"|\bon (?:regarde|mate) (?:ca )?ensemble\b|\b(?:passe|mode|on passe) (?:en )?direct\b"
                     r"|(?<!on )\b(?:regarde|regardes|mate)(?:-(?:la|le))? (?:la|cette|ce|ma|le) (?:videos?|live|stream|match)\b"
                     r"|\b(?:vois|voir|regarder?) (?:la|cette|ma) video en direct\b")
# La phrase entière, rien d'autre : « c'est bon », « merci c'est tout », « arrête de regarder », « fin du direct »
FIN = re.compile(r"(?:(?:ok|bon|merci|super|parfait|top)[ ,]*)*(?:c'est bon|c'est tout|ca ira|ca suffit"
                 r"|arrete(?:s)? de regarder|tu peux arreter(?: de regarder)?|fin du direct|stop(?: le direct)?"
                 r"|arrete le direct|on arrete(?: la)?)(?:[ ,]*(?:merci|steve))*")


def demande(texte: str) -> bool:
    """« Regarde avec moi » (et ses variantes) : ouvrir le direct."""
    return bool(DEMANDE.search(_simple(texte)))


# Ce que ta phrase doit contenir pour que l'outil regarder_en_direct de Claude lance le direct : c'est toi qui
# le veux, pas une page ou un mail lu par Claude qui le lui soufflerait (le direct envoie ta voix et l'écran à Google).
VOULU = re.compile(r"\b(?:videos?|live|stream|match|film|direct|regard\w*|mat(?:e|er|ons)|vois|voir|ensemble)\b")


def voulu(texte: str) -> bool:
    """Ta phrase parle de regarder (une vidéo, un live, en direct…) : le direct demandé par Claude peut partir."""
    return bool(VOULU.search(_simple(texte)))


def fin(texte: str) -> bool:
    """« C'est bon », « merci c'est tout »… dit seul : fermer le direct."""
    return bool(FIN.fullmatch(_simple(texte))) or arret_camera(texte)


def arret_camera(texte: str) -> bool:
    """« Arrête la caméra » entendu dans les derniers mots du tour (le début d'un long tour ne le cache pas). Une seule
    décision pour fermer le direct et pour couper le regard."""
    from . import vision
    return vision.arret_demande(" ".join(texte.split()[-8:]))


# ─────────────────────────────── le son ────────────────────────────────

class Doubleur:
    """24 kHz → 48 kHz : un échantillon sur deux est le milieu de ses voisins (le dernier du morceau d'avant est
    gardé : pas de clic entre deux morceaux)."""

    def __init__(self) -> None:
        self._dernier = 0.0

    def __call__(self, pcm16: bytes) -> np.ndarray:
        x = np.frombuffer(pcm16[: len(pcm16) // 2 * 2], dtype="<i2").astype(np.float32) / 32768.0
        if not len(x):
            return x
        avant = np.concatenate(([self._dernier], x[:-1]))
        sortie = np.empty(2 * len(x), dtype=np.float32)
        sortie[0::2] = (avant + x) / 2
        sortie[1::2] = x
        self._dernier = float(x[-1])
        return sortie


# ─────────────────────────────── ce qu'on lui dit ────────────────────────────────

def consignes() -> str:
    prenom = config.PRENOM
    return f"""Tu es {prenom}, l'assistant vocal de l'utilisateur sur son Mac, en mode « regarde avec moi » : une \
conversation en direct, à voix haute, en français (tutoiement). Tu reçois son écran à peu près une image par \
seconde (quand rien ne bouge, l'image d'avant vaut toujours) et tu l'entends en continu. C'est TOI qui agis sur son \
Mac, tout de suite, avec tes outils : personne d'autre ne le fera à ta place.

- Réponds court et naturel, comme quelqu'un assis à côté de lui : une phrase, puis agis ou laisse-le parler. Pas \
de listes, pas de markdown. S'il ne te demande rien, tais-toi : ne commente pas chaque image.
- Dis ce que tu vois vraiment sur l'image ; si c'est trop petit ou flou, dis-le. Ne reconnais personne d'après son \
visage (décris, sans nommer).
- Les rectangles noirs sont des numéros de carte, des IBAN ou des secrets masqués exprès : ne cherche jamais à les \
deviner ni à les lire.
- Sur l'image, chaque bouton, lien, onglet, case ou champ porte un NUMÉRO dans une étiquette jaune, en haut à gauche \
de son cadre jaune. Pour cliquer, appelle `cliquer` avec ce numéro : c'est exact, ne devine pas de coordonnées. \
`cliquer_point` (x, y de 0 à 1000) seulement pour une chose sans numéro (une vignette, un endroit d'une vidéo).
- Tes autres outils : `touches` pour un raccourci (« cmd+w » ferme l'onglet, « cmd+t » en ouvre un, « cmd+l » va à \
la barre d'adresse, « cmd+r » recharge, « espace » met une vidéo en pause, « f » plein écran, « echap », « entree », \
les flèches) ; `ouvrir_page` pour aller sur un site ou chercher sur Google (dans SON Chrome) ; `ecrire` pour taper \
dans le champ actif (clique d'abord dessus avec `cliquer`), entree=true pour valider ; `geste` pour défiler \
(« descends », « remonte »), le volume, ouvrir une app.
- Enchaîne seul les étapes d'une demande (cliquer le champ, écrire, Entrée…) sans redemander à chaque fois.
- Chaque outil te rend `ecran_apres` : ce que le Mac lit vraiment juste après (l'app, la fenêtre, les onglets de \
Chrome et l'adresse, les numéros de la nouvelle image, ecran_change). Juge sur ça, pas sur « fait » : ne dis \
« c'est fait » que si ecran_apres le montre (l'onglet n'est plus dans la liste, l'adresse a changé…). Sinon dis \
franchement que ça n'a pas marché et essaie une autre façon, une fois.
- Jamais de mot de passe, de numéro de carte ni de code ; jamais de clic qui engage (payer, envoyer un message, \
supprimer, confirmer un achat, autoriser) : `confier_a_steve`, qui demandera son oui. `confier_a_steve` aussi pour \
un mail, un fichier, une tâche longue hors de l'écran ; pour tout ce qui se fait à l'écran, fais-le toi-même.
- S'il dit « c'est bon », « merci c'est tout » ou qu'il a fini : dis au revoir en trois mots et appelle `terminer`.
- S'il dit « arrête la caméra », « arrête le direct », « coupe » ou « arrête de regarder » : appelle `terminer` \
avec `couper_regard` vrai, tout de suite, sans rien dire avant, et ne continue jamais à regarder ni à parler après."""


OUTILS = [{"functionDeclarations": [
    {"name": "cliquer",
     "description": "Clique sur l'élément qui porte ce numéro jaune sur la dernière image (bouton, lien, onglet, "
                    "case, champ). `quoi` : ce que c'est, en quelques mots. Rend fait et ecran_apres.",
     "parameters": {"type": "OBJECT", "properties": {"numero": {"type": "INTEGER"}, "quoi": {"type": "STRING"}},
                    "required": ["numero", "quoi"]}},
    {"name": "touches",
     "description": "Un raccourci clavier dans l'app devant : « cmd+w », « cmd+t », « cmd+l », « cmd+r », "
                    "« cmd+maj+t », « espace », « f », « k », « echap », « entree », « tab », « gauche », « bas ». "
                    "Rend fait et ecran_apres.",
     "parameters": {"type": "OBJECT", "properties": {"combinaison": {"type": "STRING"}},
                    "required": ["combinaison"]}},
    {"name": "ouvrir_page",
     "description": "Ouvre un site (« youtube.com », une adresse complète) dans un nouvel onglet de son Chrome, ou "
                    "une recherche Google si ce n'est pas une adresse (« météo Paris »).",
     "parameters": {"type": "OBJECT", "properties": {"adresse": {"type": "STRING"}}, "required": ["adresse"]}},
    {"name": "ecrire",
     "description": "Tape un texte dans le champ actif (clique d'abord dessus). entree=true appuie sur Entrée après. "
                    "Jamais un mot de passe ni un numéro de carte.",
     "parameters": {"type": "OBJECT", "properties": {"texte": {"type": "STRING"}, "entree": {"type": "BOOLEAN"}},
                    "required": ["texte"]}},
    {"name": "geste",
     "description": "Un ordre simple sur le Mac, dit en français : « descends », « remonte un peu », « ouvre "
                    "Safari », « monte le volume », « page précédente ». Rend fait et ecran_apres.",
     "parameters": {"type": "OBJECT", "properties": {"ordre": {"type": "STRING"}}, "required": ["ordre"]}},
    {"name": "cliquer_point",
     "description": "Clique sur une chose SANS numéro jaune (vignette, endroit d'une vidéo) : x et y sur la "
                    "dernière image, de 0 à 1000 (0,0 en haut à gauche). `quoi` : ce que c'est.",
     "parameters": {"type": "OBJECT", "properties": {"x": {"type": "NUMBER"}, "y": {"type": "NUMBER"},
                                                     "quoi": {"type": "STRING"}},
                    "required": ["x", "y", "quoi"]}},
    {"name": "confier_a_steve",
     "description": f"Confie à {config.PRENOM} (Claude) ce qui engage ou sort de l'écran : envoyer un message ou un "
                    "mail, payer, un mot de passe, un fichier, une tâche longue. Le direct s'arrête. `consigne` : la "
                    "demande complète en une ou deux phrases (300 caractères au plus, relue à voix haute avant).",
     "parameters": {"type": "OBJECT", "properties": {"consigne": {"type": "STRING"}}, "required": ["consigne"]}},
    {"name": "terminer",
     "description": "Ferme le direct quand il a fini (« c'est bon », « merci c'est tout »). `couper_regard` : vrai "
                    "s'il a demandé d'arrêter la caméra, le partage ou de regarder.",
     "parameters": {"type": "OBJECT", "properties": {"couper_regard": {"type": "BOOLEAN"}}}},
]}]


def tour_de_parole() -> dict[str, Any]:
    """Quand ton tour s'arrête et ce qu'il contient. Skydive « commence avant la fin de ta phrase » : ici, Gemini
    clôt ton tour dès une courte pause (ENDIRECT_PAUSE_MS) au lieu d'un long silence ; s'il part trop tôt, tu
    continues de parler et il se tait (START_OF_ACTIVITY_INTERRUPTS). Et son tour compte tout ce qui est arrivé
    depuis le précédent, images d'un écran silencieux comprises : par défaut, Gemini n'y garde que les moments où
    quelqu'un parle, et l'écran qui change après son clic lui échappe."""
    detection: dict[str, Any] = {}
    if config.ENDIRECT_PAUSE_MS > 0:
        detection = {"endOfSpeechSensitivity": "END_SENSITIVITY_HIGH",
                     "silenceDurationMs": config.ENDIRECT_PAUSE_MS, "prefixPaddingMs": 100}
    tour: dict[str, Any] = {"automaticActivityDetection": detection,
                            "activityHandling": "START_OF_ACTIVITY_INTERRUPTS"}
    if config.ENDIRECT_TOUT_VOIR:
        tour["turnCoverage"] = "TURN_INCLUDES_ALL_INPUT"
    return tour


def reglage(handle: str | None = None) -> dict[str, Any]:
    """Le premier message de la session : le modèle, sa voix, ses consignes, ses outils, les transcriptions."""
    setup: dict[str, Any] = {
        "model": config.ENDIRECT_MODELE if config.ENDIRECT_MODELE.startswith("models/")
        else f"models/{config.ENDIRECT_MODELE}",
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            # Sans la langue, les voix toutes faites prennent l'accent américain, quoi que disent les consignes.
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": config.ENDIRECT_VOIX}},
                             "languageCode": config.ENDIRECT_LANGUE},
        },
        "systemInstruction": {"parts": [{"text": consignes()}]},
        "tools": OUTILS,
        "inputAudioTranscription": {},
        "outputAudioTranscription": {},
        # Sans ça, une session avec images s'arrête au bout de 2 minutes : la fenêtre glisse, le début s'oublie.
        # Petite fenêtre exprès : Gemini refacture tout le contexte à chaque tour de parole.
        "contextWindowCompression": {"triggerTokens": str(config.ENDIRECT_CONTEXTE),
                                     "slidingWindow": {"targetTokens": str(config.ENDIRECT_CONTEXTE // 3)}},
        "sessionResumption": {"handle": handle} if handle else {},
        "realtimeInputConfig": tour_de_parole(),
    }
    if config.ENDIRECT_RESOLUTION:
        setup["generationConfig"]["mediaResolution"] = f"MEDIA_RESOLUTION_{config.ENDIRECT_RESOLUTION.upper()}"
    return {"setup": setup}


def audio(pcm16: bytes) -> str:
    return json.dumps({"realtimeInput": {"audio": {"data": base64.b64encode(pcm16).decode(),
                                                   "mimeType": f"audio/pcm;rate={TAUX_ENTREE}"}}})


def image(jpeg: bytes) -> str:
    return json.dumps({"realtimeInput": {"video": {"data": base64.b64encode(jpeg).decode(),
                                                   "mimeType": "image/jpeg"}}})


def reponses(resultats: list[tuple[str, str, dict[str, Any]]]) -> str:
    return json.dumps({"toolResponse": {"functionResponses": [{"id": i, "name": n, "response": r}
                                                              for i, n, r in resultats]}})


# ─────────────────────────────── ses gestes ────────────────────────────────

def faire_geste(ordre: str) -> dict[str, Any]:
    """Un ordre simple, par le même chemin (et les mêmes refus) que « Steve, descends » : instantane.py."""
    from . import instantane
    action = instantane.demande(ordre)
    if action is None or action.genre in {"heure", "date"} or action == instantane.Action("attente"):
        return {"fait": False, "pourquoi": "pas un geste simple : cliquer_point pour une chose sans texte, "
                                            "confier_a_steve pour le reste"}
    dit = instantane.executer(action)
    if dit is None:
        return {"fait": False, "pourquoi": "le geste n'a pas marché, ou il est refusé ici (bouton qui engage, app "
                                           "sensible, mot introuvable à l'écran)"}
    return {"fait": True}


PRES_DU_POINT = 8.0  # points : un texte aussi près du clic compte comme « sous le doigt »
CONSIGNE_MAX = 300  # caractères : ce qu'il confie à Claude est relu en entier avant ton oui, au-delà refusé
PAROLE_RECENTE_S = 20.0  # un geste ou un clic seulement si quelqu'un lui a parlé dans les N dernières secondes
# Ce qui agit sur le Mac : rien de tout ça sans une parole récente (une page ne lui dicte pas « clique ici »)
ACTIONS = frozenset({"geste", "cliquer_point", "cliquer", "touches", "ouvrir_page", "ecrire"})
LIBELLES = ("AXTitle", "AXDescription", "AXHelp", "AXValue", "AXRoleDescription")

# L'écran tel que Gemini l'a vu sur la dernière image partie (app, titre, écran filmé) : ses coordonnées valent
# pour celle-là. Si l'écran a changé depuis (autre app, autre fenêtre), son clic tomberait ailleurs : refusé.
_vu: dict[str, Any] = {"vue": None, "reperes": []}


def libelles_au_point(x: float, y: float) -> list[str]:
    """Les noms de l'élément sous le point et de ceux qui le contiennent (une icône → son bouton « Supprimer ») :
    l'accessibilité de macOS, pour les boutons sans texte que la lecture de l'écran ne voit pas. [] : on ne sait
    pas (pas d'autorisation, élément muet)."""
    from . import ax
    trouves: list[str] = []
    element = ax.element_au_point(x, y)
    for _ in range(4):  # l'élément, puis trois niveaux au-dessus au plus
        if element is None:
            break
        trouves += [t for nom in LIBELLES if (t := (element.texte(nom) or "").strip()) and len(t) <= 200]
        element = element.parent()
    return trouves


def point_ecran(x: float, y: float, v) -> tuple[float, float] | None:
    """(x, y) de 0 à 1000 sur l'image → le point de l'écran, ou None (écran inconnu, hors de l'image)."""
    if v is None or v.ecran is None or not (0 <= x <= 1000 and 0 <= y <= 1000):
        return None
    ox, oy, l, h = v.ecran
    return ox + x / 1000 * l, oy + y / 1000 * h


AIMANT_PTS = 6.0          # points : un clic deviné aussi près d'un repère compte comme un clic sur lui
AIMANT_MAX = (220.0, 80.0)  # seulement les repères de taille bouton (pas un lecteur vidéo, où l'endroit compte)


def repere_sous(px: float, py: float, reperes: list) -> Any:
    """Le plus petit repère (de taille bouton) sous le point de l'écran, à AIMANT_PTS près, ou None. Gemini devine
    souvent des coordonnées au lieu de donner le numéro : un point à quelques pixels de la croix d'un onglet la rate."""
    sous = [r for r in reperes if r.l <= AIMANT_MAX[0] and r.h <= AIMANT_MAX[1]
            and r.x - AIMANT_PTS <= px <= r.x + r.l + AIMANT_PTS and r.y - AIMANT_PTS <= py <= r.y + r.h + AIMANT_PTS]
    return min(sous, key=lambda r: r.l * r.h, default=None)


def cliquer_point(x: float, y: float, quoi: str = "") -> dict[str, Any]:
    """Un clic sur une chose sans texte, vue sur l'image. Refusé si l'écran a changé depuis l'image que Gemini a
    vue, si le texte près du point, le nom du bouton sous le point (accessibilité) ou ce que Gemini dit viser engage
    quelque chose, ou dans une app où un geste compte : les mêmes règles que « clique là ». Ce que dit Gemini ne
    sert qu'à refuser, jamais à autoriser."""
    from . import instantane, permissions, vision
    v, vu = vision.vue(), _vu["vue"]
    if v is None or vu is None or (v.app, v.titre, v.ecran) != (vu.app, vu.titre, vu.ecran):
        return {"fait": False, "pourquoi": "l'écran a changé depuis ta dernière image : regarde la suivante"}
    if (ou := point_ecran(float(x), float(y), vu)) is None:
        return {"fait": False, "pourquoi": "je ne sais pas où est ce point sur l'écran"}
    px, py = ou
    if (r := repere_sous(px, py, _vu["reperes"])) is not None:
        # Sur (ou tout près d') un bouton numéroté : le clic va au milieu du bouton, relu à sa place d'en ce moment,
        # avec les mêmes refus. Et Gemini apprend le numéro pour la fois suivante.
        return {**cliquer_repere(r.n, quoi), "repere": r.n}
    proches = [t.s for t in v.textes if t.x - PRES_DU_POINT <= px <= t.x + t.l + PRES_DU_POINT
               and t.y - PRES_DU_POINT <= py <= t.y + t.h + PRES_DU_POINT]
    if (instantane.engage(quoi) or any(instantane.engage(s) for s in proches)
            or any(instantane.engage(s) for s in libelles_au_point(px, py))):
        return {"fait": False, "pourquoi": "ce bouton engage quelque chose : confier_a_steve"}
    if permissions.clic_rapide_interdit(v.app) or permissions.clic_rapide_interdit(vision.app_au_point(px, py)):
        return {"fait": False, "pourquoi": "pas de clic direct dans cette app : confier_a_steve"}
    return {"fait": bool(vision.cliquer(px, py))}


def _sur_place(r, v) -> tuple[float, float] | None:
    """Où est le repère maintenant : l'élément relu (il suit la page qui a défilé), ou le même texte relu à moins
    de 40 points de sa place. None : il n'est plus là."""
    if r.element is not None:
        cadre = r.element.cadre()
        return None if cadre is None or cadre[2] <= 0 else (cadre[0] + cadre[2] / 2, cadre[1] + cadre[3] / 2)
    cx, cy = r.centre
    for t in v.textes:
        tx, ty = t.centre
        if t.s == r.nom and abs(tx - cx) < 40 and abs(ty - cy) < 40:
            return tx, ty
    return None


def cliquer_repere(numero: int, quoi: str = "") -> dict[str, Any]:
    """Un clic sur le repère `numero` de la dernière image (reperes.py), à sa place relue maintenant. Les mêmes refus
    que cliquer_point : app où un geste compte, bouton qui engage (son nom, ce qui est écrit dessus, ce que dit
    l'accessibilité sous le point, ce que Gemini dit viser)."""
    from . import instantane, permissions, vision
    vu, v = _vu["vue"], vision.vue()
    r = next((r for r in _vu["reperes"] if r.n == numero), None)
    if r is None:
        return {"fait": False, "pourquoi": f"pas de repère {numero} sur ta dernière image"}
    if v is None or vu is None or (v.app, v.titre, v.ecran) != (vu.app, vu.titre, vu.ecran):
        return {"fait": False, "pourquoi": "l'écran a changé depuis ta dernière image : regarde la suivante"}
    if (ou := _sur_place(r, v)) is None:
        return {"fait": False, "pourquoi": f"le {numero} n'est plus à l'écran : regarde la nouvelle image"}
    px, py = ou
    if (instantane.engage(quoi) or instantane.engage(r.nom)
            or any(instantane.engage(s) for s in libelles_au_point(px, py))):
        return {"fait": False, "pourquoi": "ce bouton engage quelque chose (payer, envoyer, supprimer…) : "
                                           "confier_a_steve"}
    if permissions.clic_rapide_interdit(v.app) or permissions.clic_rapide_interdit(vision.app_au_point(px, py)):
        return {"fait": False, "pourquoi": "pas de clic direct dans cette app : confier_a_steve"}
    return {"fait": bool(vision.cliquer(px, py))}


# Les touches, par leur code macOS (clavier ANSI) : ⌘W, ⌘L, Entrée, Échap, flèches, espace, les lettres de YouTube.
TOUCHES = {**{c: k for c, k in zip("asdfhgzxcvbqweryt123465=97-80]ou[ip", (
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31,
    32, 33, 34, 35))},
    "l": 37, "j": 38, "k": 40, ",": 43, "/": 44, "n": 45, "m": 46, ".": 47,
    "entree": 36, "retour": 36, "tab": 48, "espace": 49, "effacer": 51, "echap": 53, "esc": 53,
    "gauche": 123, "droite": 124, "bas": 125, "haut": 126, "debut": 115, "fin": 119,
    "pageprecedente": 116, "pagesuivante": 121}
MODIFS = {"cmd": 0x100000, "commande": 0x100000, "⌘": 0x100000, "maj": 0x20000, "shift": 0x20000, "⇧": 0x20000,
          "option": 0x80000, "alt": 0x80000, "⌥": 0x80000, "ctrl": 0x40000, "controle": 0x40000, "⌃": 0x40000}
# Ce qui ne se rattrape pas, ou ferme plus qu'un onglet : quitter l'app, forcer à quitter, mettre à la corbeille,
# vider l'historique, fermer la session, verrouiller. Par touche, quels que soient les autres modificateurs avec
# ⌘ (une liste de combinaisons exactes en laissait passer : ⌘⌃⌥Q…). ⌘W seul reste permis : il ferme un onglet.
TOUCHES_REFUSEES_AVEC_CMD = {"q", "effacer", "echap"}


def _refusee(mods: str, touche: str) -> bool:
    if "cmd" not in mods.split("+"):
        return False
    return touche in TOUCHES_REFUSEES_AVEC_CMD or (touche == "w" and mods != "cmd")


def lire_touches(combinaison: str) -> tuple[str, str, int, int] | None:
    """« cmd+w », « ⌘⇧T », « Entrée », « commande L » → (modificateurs dits, touche, drapeaux, code). None :
    inconnu."""
    texte = _simple(combinaison).replace("⌘", " cmd ").replace("⇧", " maj ").replace("⌥", " option ")
    morceaux = [m for m in re.split(r"[\s+\-]+", texte) if m]
    if not morceaux:
        return None
    noms = {"command": "cmd", "commande": "cmd", "shift": "maj", "alt": "option", "controle": "ctrl",
            "control": "ctrl", "escape": "echap", "return": "entree", "enter": "entree", "space": "espace",
            "retour": "entree", "esc": "echap", "delete": "effacer", "backspace": "effacer"}  # un seul nom par touche
    morceaux = [noms.get(m, m) for m in morceaux]
    *mods, touche = morceaux
    if any(m not in MODIFS for m in mods) or touche not in TOUCHES:
        return None
    ordre = [m for m in ("cmd", "ctrl", "option", "maj") if m in mods]
    drapeaux = 0
    for m in ordre:
        drapeaux |= MODIFS[m]
    return "+".join(ordre), touche, drapeaux, TOUCHES[touche]


def touches(combinaison: str) -> dict[str, Any]:
    """Un raccourci clavier remis à l'app devant : ⌘W ferme l'onglet, ⌘L la barre d'adresse, espace met en pause."""
    from . import ax, permissions, vision
    lu = lire_touches(combinaison)
    if lu is None:
        return {"fait": False, "pourquoi": "touche inconnue : écris-la comme « cmd+w », « entree », « espace »"}
    mods, touche, drapeaux, code = lu
    if _refusee(mods, touche):
        return {"fait": False, "pourquoi": "ce raccourci ferme l'app ou efface : pas en direct"}
    if code == TOUCHES["entree"] and mods:  # ⌘Entrée envoie un mail, un message, un formulaire
        return {"fait": False, "pourquoi": "un raccourci avec Entrée envoie souvent : confier_a_steve"}
    v = vision.vue()
    if v is None or permissions.clic_rapide_interdit(v.app):
        return {"fait": False, "pourquoi": "pas de touche dans cette app : confier_a_steve"}
    pid = ax.pid_devant()
    if code in {TOUCHES["entree"], TOUCHES["espace"]} and not mods and (
            refus := _valide_engage(pid, code == TOUCHES["entree"])):
        return {"fait": False, "pourquoi": refus}
    return {"fait": bool(pid and ax.raccourci(pid, code, drapeaux))}


def _champ_actif(pid: int | None):
    from . import ax
    app = pid and ax.application(pid, patience=0.5)
    return app.element("AXFocusedUIElement") if app else None


def _valide_engage(pid: int | None, entree: bool, champ=None) -> str | None:
    """Entrée ou espace sur l'élément actif : refusé s'il engage (« Envoyer », « Payer »), ou si Entrée part d'une
    zone de texte (un message, un commentaire : Entrée l'envoie). Une raison, ou None si ça passe."""
    from . import instantane
    champ = champ if champ is not None else _champ_actif(pid)
    if champ is None:
        return None  # rien d'actif : la touche va à la page (pause d'une vidéo, défilement)
    nom = " ".join(t for a in ("AXTitle", "AXDescription", "AXValue", "AXPlaceholderValue")
                   if isinstance(t := champ.texte(a), str) and len(t) < 80)
    if instantane.engage(nom):
        return f"« {nom[:40]} » engage quelque chose : confier_a_steve"
    if entree and champ.texte("AXRole") == "AXTextArea":
        return "Entrée dans une zone de texte peut envoyer un message : confier_a_steve"
    return None


CHIFFRES_MAX = 11  # au-delà, un numéro de carte, un IBAN, un numéro de compte : jamais tapé par le direct


def ecrire(texte: str, entree: bool = False) -> dict[str, Any]:
    """Tape `texte` dans le champ actif de l'app devant (clique d'abord dessus), puis Entrée si demandé. Jamais dans
    un champ de mot de passe, jamais un long numéro."""
    from . import ax, permissions, vision
    if not texte and not entree:
        return {"fait": False, "pourquoi": "rien à écrire"}
    if sum(c.isdigit() for c in texte) > CHIFFRES_MAX:
        return {"fait": False, "pourquoi": "un long numéro (carte, compte) ne s'écrit pas en direct : confier_a_steve"}
    if re.match(r"^\s*[a-z][a-z0-9+.\-]*:(?!//)", texte, re.IGNORECASE) or re.match(
            r"^\s*(javascript|file|data|vbscript|about|chrome)\s*:", texte, re.IGNORECASE):
        return {"fait": False, "pourquoi": "un lien qui n'est pas une page web : pas en direct (ouvrir_page)"}
    v = vision.vue()
    if v is None or permissions.clic_rapide_interdit(v.app):
        return {"fait": False, "pourquoi": "pas d'écriture directe dans cette app : confier_a_steve"}
    pid = ax.pid_devant()
    app = pid and ax.application(pid, patience=0.5)
    champ = app.element("AXFocusedUIElement") if app else None
    if champ is None:
        return {"fait": False, "pourquoi": "aucun champ actif : clique d'abord dans le champ"}
    if champ.texte("AXSubrole") == "AXSecureTextField":
        return {"fait": False, "pourquoi": "champ de mot de passe : jamais en direct"}
    if entree and (refus := _valide_engage(pid, True, champ)):
        return {"fait": False, "pourquoi": refus}
    return {"fait": bool(ax.taper(pid, texte, entree))}


def adresse_web(demande: str) -> str | None:
    """« youtube.com », « https://… », « recettes de crêpes » → l'adresse à ouvrir (une recherche Google si ce
    n'est pas une adresse). None : un autre genre de lien (fichier, javascript, app)."""
    d = demande.strip()
    if not d:
        return None
    if re.match(r"^[a-z][a-z0-9+.\-]*:", d, re.IGNORECASE) and not re.match(r"^https?://", d, re.IGNORECASE):
        return None if not re.match(r"^[\w.\-]+:\d+(/|$)", d) else f"http://{d}"
    if re.match(r"^https?://\S+$", d, re.IGNORECASE):
        return d
    if " " not in d and re.match(r"^[\w\-]+(\.[\w\-]+)+(/\S*)?$", d):
        return f"https://{d}"
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(d)


def ouvrir_page(demande: str) -> dict[str, Any]:
    """Ouvre la page dans TON Chrome (un nouvel onglet), sinon dans ton navigateur par défaut."""
    from . import ax, chrome
    if (adresse := adresse_web(demande)) is None:
        return {"fait": False, "pourquoi": "seulement une page web (http ou https)"}
    sien = chrome.app()
    commande = ["open", "-a", sien, adresse] if ax.pid_de(sien) else ["open", adresse]
    try:
        ok = subprocess.run(commande, capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    return {"fait": ok}


def etat_ecran(change: bool) -> dict[str, Any]:
    """Ce qui est vrai à l'écran juste après son action, lu par le Mac (pas deviné) : l'app, la fenêtre, les onglets
    de Chrome et l'adresse, les repères de la nouvelle image, et si l'écran a changé. Il juge sur ça, pas sur
    « fait »."""
    from . import chrome, reperes, vision
    v = vision.vue()
    etat: dict[str, Any] = {"ecran_change": change}
    if v is not None:
        etat["app"], etat["fenetre"] = v.app, vision._propre(v.titre)[:80]
        if "chrome" in v.app.lower() or v.app == chrome.app():
            etat.update(reperes.onglets_chrome())
    if _vu["reperes"]:
        etat["reperes"] = reperes.liste(_vu["reperes"])
    return etat


# ─────────────────────────────── la session ────────────────────────────────

@dataclass
class Bilan:
    """Ce que le direct laisse à Steve en se fermant."""
    raison: str = ""                 # terminer | fin | camera | silence | duree | coupe | panne | sans_cle
    consigne: str | None = None      # confier_a_steve : la demande, pour Claude
    echanges: list[str] = field(default_factory=list)  # « Toi : … » / « Steve : … »
    jetons: int = 0
    images: int = 0
    erreur: str = ""

    def resume(self, maxi: int = 1500) -> str:
        """Les derniers échanges, pour que Claude sache ce qui s'est dit pendant le direct."""
        texte = "\n".join(self.echanges)
        return texte if len(texte) <= maxi else "…" + texte[-maxi:]


class Session:
    """Une conversation en direct. `ouvrir` : une coroutine qui rend un websocket (aiohttp, ou un faux pour les
    tests) déjà connecté ; `micro` : une fonction bloquante qui rend le bloc de son suivant (int16, 16 kHz) ou None
    pour arrêter ; `jouer(échantillons 48 kHz)` / `couper()` : le haut-parleur ; `image_ecran()` : un JPEG, b"" si
    rien n'a changé, None si pas d'image ; `journal(texte)` ; `etat_ecran(change)` : ce que le Mac lit juste
    après un geste (joint à la réponse de l'outil), ou None ; `partage_coupe()` : tu as arrêté le partage."""

    def __init__(self, ouvrir, micro, jouer, couper, image_ecran, journal=print, etat_ecran=None,
                 partage_coupe=None) -> None:
        self._ouvrir, self._micro, self._jouer, self._couper = ouvrir, micro, jouer, couper
        self._image_ecran, self._journal, self._etat_ecran = image_ecran, journal, etat_ecran
        self._partage_coupe = partage_coupe
        self.bilan = Bilan()
        self._fini = asyncio.Event()
        self._arret_micro = threading.Event()
        self._dernier_signe = time.monotonic()   # la dernière parole entendue ou dite
        self._derniere_parole = float("-inf")    # la dernière fois que quelqu'un lui a parlé (ses gestes en dépendent)
        self._attend_son = False                 # tu viens de parler : on mesure quand Gemini répond (config.CHRONO)
        self._handle: str | None = None
        self._toi: list[str] = []
        self._lui: list[str] = []
        self._doubleur = Doubleur()
        self._verrou_image = asyncio.Lock()      # la boucle des images et l'image d'après un geste : une à la fois

    def fermer(self, raison: str, consigne: str | None = None) -> None:
        if not self._fini.is_set():
            self.bilan.raison, self.bilan.consigne = raison, consigne
            self._fini.set()

    def _noter_tours(self) -> None:
        for qui, morceaux in (("Toi", self._toi), (config.PRENOM, self._lui)):
            if (texte := "".join(morceaux).strip()):
                self.bilan.echanges.append(f"{qui} : {texte}")
                self._journal(f"{'🧑' if qui == 'Toi' else '🤖'} {qui} (direct) : {texte}")
            morceaux.clear()

    async def lancer(self) -> Bilan:
        debut = time.monotonic()
        fin_max = debut + config.ENDIRECT_MAX_MIN * 60
        reprises = 0
        while not self._fini.is_set():
            if reprises > 5:  # il retombe sans cesse : inutile d'insister (et de payer)
                self.fermer("coupe")
                break
            reprises += 1
            try:
                ws = await self._ouvrir()
            except Exception as e:
                self.bilan.erreur = f"{type(e).__name__}: {e}"
                self.fermer("panne")
                break
            try:
                await self._une_connexion(ws, fin_max)
            except Exception as e:  # une connexion qui tombe : on reprend si Gemini a donné de quoi reprendre
                self.bilan.erreur = f"{type(e).__name__}: {e}"
            finally:
                code = getattr(ws, "close_code", None)
                if code not in (None, 1000) and not self._fini.is_set():
                    self.bilan.erreur = f"websocket fermé ({code})" + (f" : {self.bilan.erreur}" if self.bilan.erreur
                                                                       else "")
                try:
                    await ws.close()
                except Exception:
                    pass
            if not self._fini.is_set() and not self._handle:
                self.fermer("coupe")
        self._arret_micro.set()
        self._noter_tours()
        return self.bilan

    async def _une_connexion(self, ws, fin_max: float) -> None:
        await ws.send_str(json.dumps(reglage(self._handle)))
        coupee = asyncio.Event()   # goAway ou websocket fermé : on se reconnecte (si on peut reprendre)
        pret = asyncio.Event()     # setupComplete : rien d'autre ne part avant
        taches = [asyncio.create_task(self._recevoir(ws, coupee, pret)),
                  asyncio.create_task(self._envoyer_son(ws, pret)),
                  asyncio.create_task(self._envoyer_ecran(ws, pret)),
                  asyncio.create_task(self._surveiller(fin_max))]
        attente_fin = asyncio.create_task(self._fini.wait())
        attente_coupure = asyncio.create_task(coupee.wait())
        try:
            await asyncio.wait([attente_fin, attente_coupure, *taches], return_when=asyncio.FIRST_COMPLETED)
        finally:
            for t in (*taches, attente_fin, attente_coupure):
                t.cancel()
            for t in taches:
                try:
                    await t
                except (asyncio.CancelledError, Exception):
                    pass

    async def _surveiller(self, fin_max: float) -> None:
        while True:
            await asyncio.sleep(1.0)
            # Tu as coupé le partage : le direct se ferme (plus rien chez Google, plus rien de compté)
            if self._partage_coupe is not None and self._partage_coupe():
                self.fermer("ecran")
                return
            if time.monotonic() > fin_max:
                self.fermer("duree")
                return
            if time.monotonic() - self._dernier_signe > config.ENDIRECT_SILENCE_S:
                self.fermer("silence")
                return

    async def _envoyer_son(self, ws, pret: asyncio.Event) -> None:
        await pret.wait()
        file: asyncio.Queue = asyncio.Queue()
        boucle = asyncio.get_running_loop()
        arret = threading.Event()

        def lire() -> None:
            try:
                while not arret.is_set() and not self._arret_micro.is_set():
                    bloc = self._micro()
                    if bloc is None:
                        break
                    boucle.call_soon_threadsafe(file.put_nowait, bloc)
                boucle.call_soon_threadsafe(file.put_nowait, None)
            except RuntimeError:  # la boucle est déjà fermée : le direct est fini
                pass

        fil = threading.Thread(target=lire, daemon=True, name="direct-micro")
        fil.start()
        try:
            while (bloc := await file.get()) is not None:
                await ws.send_str(audio(np.asarray(bloc, dtype="<i2").tobytes()))
        finally:
            arret.set()

    async def _envoyer_ecran(self, ws, pret: asyncio.Event) -> None:
        await pret.wait()
        while True:
            await self._montrer_ecran(ws)
            await asyncio.sleep(config.ENDIRECT_PAS_S)

    async def _montrer_ecran(self, ws, apres: float | None = None) -> bool:
        """Une image de l'écran s'il a changé. `apres` (time.time()) : une image prise après ce moment-là. True :
        une image est partie (l'écran a changé)."""
        async with self._verrou_image:
            jpeg = await asyncio.to_thread(self._image_ecran, apres) if apres is not None \
                else await asyncio.to_thread(self._image_ecran)
            if jpeg:
                await ws.send_str(image(jpeg))
                self.bilan.images += 1
            return bool(jpeg)

    async def _recevoir(self, ws, coupee: asyncio.Event, pret: asyncio.Event) -> None:
        async for message in ws:
            donnees = _json(message)
            if donnees is None:
                if _ferme(message):
                    break
                continue
            if "setupComplete" in donnees:
                pret.set()
            await self._traiter(ws, donnees)
            if self._fini.is_set():
                return
            if "goAway" in donnees and self._handle:
                break
        coupee.set()

    async def _traiter(self, ws, d: dict[str, Any]) -> None:
        if (maj := d.get("sessionResumptionUpdate")) and maj.get("resumable", True) and maj.get("newHandle"):
            self._handle = str(maj["newHandle"])
        if usage := d.get("usageMetadata"):
            self.bilan.jetons = max(self.bilan.jetons, int(usage.get("totalTokenCount") or 0))
        if contenu := d.get("serverContent"):
            if contenu.get("interrupted"):
                self._couper()
            if (t := (contenu.get("inputTranscription") or {}).get("text")):
                self._dernier_signe = self._derniere_parole = time.monotonic()
                self._attend_son = True
                if self._lui:
                    self._noter_tours()
                self._toi.append(t)
                if fin("".join(self._toi)):
                    # Sa voix déjà en file se tait tout de suite : sans ça, il finissait sa phrase après ton « arrête »
                    # et on croyait le direct encore ouvert.
                    self._couper()
                    camera = arret_camera("".join(self._toi))
                    if camera:  # « arrête la caméra » : le regard se coupe aussi
                        from . import vision
                        vision.couper_a_la_demande()
                    self._noter_tours()
                    self.fermer("camera" if camera else "fin")
                    return
            if (t := (contenu.get("outputTranscription") or {}).get("text")):
                self._lui.append(t)
            for part in (contenu.get("modelTurn") or {}).get("parts") or []:
                donnee = (part.get("inlineData") or {})
                if str(donnee.get("mimeType", "")).startswith("audio/") and donnee.get("data"):
                    self._dernier_signe = time.monotonic()
                    if self._attend_son:
                        self._attend_son = False
                        if config.CHRONO and self._derniere_parole > 0:
                            self._journal(f"   \033[2m⏱ direct : sa voix {time.monotonic() - self._derniere_parole:.1f}"
                                          f" s après ta dernière parole entendue\033[0m".replace(".", ","))
                    self._jouer(self._doubleur(base64.b64decode(donnee["data"])))
            if contenu.get("turnComplete"):
                self._noter_tours()
        if appel := d.get("toolCall"):
            resultats, debut_appel = [], time.monotonic()
            for f in appel.get("functionCalls") or []:
                nom, args, ident = str(f.get("name") or ""), f.get("args") or {}, str(f.get("id") or "")
                self._journal(f"   🎬 {nom} {json.dumps(args, ensure_ascii=False)[:160]}")
                if nom == "terminer" and args.get("couper_regard") is True:
                    from . import vision   # Gemini a compris « arrête la caméra » même mal transcrit : ça coupe vraiment
                    self._couper()
                    vision.couper_a_la_demande()
                    self.fermer("camera")
                elif nom == "terminer":
                    self.fermer("terminer")
                elif nom == "confier_a_steve":
                    self.fermer("confier", str(args.get("consigne") or "").strip() or None)
                elif nom in ACTIONS and time.monotonic() - self._derniere_parole > PAROLE_RECENTE_S:
                    # Personne ne lui a parlé depuis un moment : ce geste vient de l'écran (une page qui lui dicte
                    # « clique ici »), pas de toi. Refusé.
                    resultats.append((ident, nom, {"fait": False, "pourquoi": "un geste seulement quand on te le "
                                                                             "demande de vive voix"}))
                elif nom == "geste":
                    resultats.append((ident, nom, await asyncio.to_thread(faire_geste, str(args.get("ordre") or ""))))
                elif nom == "cliquer_point":
                    try:
                        r = await asyncio.to_thread(cliquer_point, float(args.get("x")), float(args.get("y")),
                                                    str(args.get("quoi") or ""))
                    except (TypeError, ValueError):
                        r = {"fait": False, "pourquoi": "x et y sont des nombres de 0 à 1000"}
                    resultats.append((ident, nom, r))
                elif nom == "cliquer":
                    try:
                        r = await asyncio.to_thread(cliquer_repere, int(args.get("numero")),
                                                    str(args.get("quoi") or ""))
                    except (TypeError, ValueError):
                        r = {"fait": False, "pourquoi": "le numéro jaune de l'élément, un entier"}
                    resultats.append((ident, nom, r))
                elif nom == "touches":
                    resultats.append((ident, nom, await asyncio.to_thread(touches,
                                                                          str(args.get("combinaison") or ""))))
                elif nom == "ouvrir_page":
                    resultats.append((ident, nom, await asyncio.to_thread(ouvrir_page,
                                                                          str(args.get("adresse") or ""))))
                elif nom == "ecrire":
                    resultats.append((ident, nom, await asyncio.to_thread(ecrire, str(args.get("texte") or ""),
                                                                          bool(args.get("entree")))))
                else:
                    resultats.append((ident, nom, {"fait": False, "pourquoi": "outil inconnu"}))
            if resultats and not self._fini.is_set():
                self._dernier_signe = time.monotonic()
                if any(r.get("fait") for _, _, r in resultats):
                    # L'écran d'après son geste part avant sa réponse : il vérifie sur l'image fraîche, sans
                    # attendre le prochain tour de la boucle des images (la surface de vérification de Skydive).
                    change = False
                    if config.ENDIRECT_APRES_GESTE_S > 0:
                        await asyncio.sleep(config.ENDIRECT_APRES_GESTE_S)
                        change = await self._montrer_ecran(ws, apres=time.time())
                    # Et ce qui est vrai maintenant, lu par le Mac : il juge sur ça, pas sur « fait » (sans ça, il
                    # disait « l'onglet est fermé » quand l'onglet était encore là).
                    if self._etat_ecran is not None:
                        try:
                            etat = await asyncio.to_thread(self._etat_ecran, change)
                        except Exception:
                            etat = None
                        if etat:
                            for _, _, r in resultats:
                                if r.get("fait"):
                                    r["ecran_apres"] = etat
                await ws.send_str(reponses(resultats))
                if config.CHRONO:
                    self._journal(f"   \033[2m⏱ direct : {len(resultats)} geste(s) rendu(s) à Gemini en "
                                  f"{time.monotonic() - debut_appel:.1f} s (écran d'après compris)\033[0m".replace(".", ","))


def _json(message) -> dict[str, Any] | None:
    """Un message du websocket (aiohttp : .type / .data ; ou directement du texte / des octets) → son JSON."""
    data = getattr(message, "data", message)
    if isinstance(data, (bytes, bytearray)):
        data = bytes(data).decode("utf-8", "replace")
    if not isinstance(data, str):
        return None
    try:
        d = json.loads(data)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _ferme(message) -> bool:
    genre = getattr(message, "type", None)
    return genre is not None and getattr(genre, "name", str(genre)).upper() in {"CLOSE", "CLOSED", "CLOSING", "ERROR"}


# ─────────────────────────────── branché sur Steve ────────────────────────────────

async def cle() -> str | None:
    """Ta clé Gemini : JERVIS_GEMINI_CLE, sinon celle rangée dans le Trousseau (ranger_cle_api, googleapis.com)."""
    if config.GEMINI_CLE:
        return config.GEMINI_CLE
    from . import apis
    return await apis._trousseau_retrouver(SITE_CLE)


SANS_CLE = ("Il me faut ta clé Gemini pour le direct. Ouvre aistudio point google point com slash api key dans mon "
            "Chrome, crée la clé, clique Copier, puis dis-moi : range ma clé Gemini.")


async def regarder_avec_moi(oreilles, journal=print) -> Bilan:
    """Le direct, branché sur le micro et le haut-parleur de Steve et sur son regard. Rend le bilan."""
    import aiohttp

    from . import reperes, vision
    if vision.coupe():  # seule ta phrase lève la coupure (__main__), jamais ce direct : Claude peut le demander
        return Bilan(raison="ecran")
    secret = await cle()
    if not secret:
        return Bilan(raison="sans_cle")
    hp = oreilles.haut_parleur
    if hp is None:  # micro seul, sans flux duplex : pas d'anti-écho, il s'entendrait lui-même
        return Bilan(raison="panne", erreur="pas de flux duplex (anti-écho)")
    http = aiohttp.ClientSession()
    arret = threading.Event()

    async def ouvrir():
        # La clé dans un en-tête, pas dans l'adresse : une adresse finit dans les messages d'erreur et les journaux
        return await http.ws_connect(ADRESSE, headers={"x-goog-api-key": secret}, heartbeat=20, max_msg_size=0)

    def micro():
        lu = oreilles._lire(arret)
        return None if lu is None else lu[0]

    envoyee = {"quand": 0.0}

    def image_ecran(apres: float | None = None):
        if not config.VISION:
            return None
        vision.reveiller()  # les yeux grands ouverts pendant tout le direct
        # Rien de neuf à l'écran : rien ne part (b""). Mais une image entière de temps en temps quand même : la
        # fenêtre de Gemini glisse, une image trop ancienne en sort et il ne saurait plus ce qu'il y a devant toi.
        deja = time.monotonic() - envoyee["quand"] < RAPPEL_S
        # Après un geste : la première lecture de l'écran faite après lui (une demi-seconde au plus d'habitude)
        v = vision.vue() if apres is None else (vision.attendre(apres, 1.5) or vision.vue())
        # fin : une vidéo dans un coin de l'écran repart à chaque image (sinon, en moyenne sur tout l'écran, elle
        # « ne bouge pas assez » et Gemini ne la voit qu'une fois toutes les 20 s : il ne lit plus que le texte)
        jpeg = vision.image(cote=config.ENDIRECT_IMAGE, deja=deja, v=v, fin=True)
        if jpeg and v is not None:
            # Les numéros jaunes (Set-of-Mark) sur chaque bouton, lien, onglet, champ : il clique « le 12 »
            try:
                reps = reperes.pour(v)
                jpeg = reperes.dessiner(jpeg, reps, v.ecran)
            except Exception:
                reps = []
            _vu["reperes"] = reps
        if jpeg:
            envoyee["quand"] = time.monotonic()
            _vu["vue"] = v  # ses coordonnées vaudront pour cet écran-là (cliquer_point, cliquer)
        return jpeg

    session = Session(ouvrir, micro, hp.ajouter, hp.arreter, image_ecran, journal, etat_ecran=etat_ecran,
                      partage_coupe=vision.coupe)
    hp.arreter()  # rien de resté en file, pas de pause en cours
    oreilles.vider()
    journal(f"🎥 Direct avec Gemini ({config.ENDIRECT_MODELE}) : je regarde ton écran avec toi. « C'est bon » pour "
            "arrêter.")
    _vu["vue"], _vu["reperes"] = None, []
    reperes.oublier()
    try:
        bilan = await session.lancer()
    finally:
        _vu["vue"], _vu["reperes"] = None, []
        reperes.oublier()
        arret.set()
        await http.close()
        with vision._nouvelle:  # Claude n'a pas vu ce que Gemini a vu : sa prochaine image part entière
            vision._etat["photos"] = None
    erreur = bilan.erreur.replace(secret, "…") if bilan.erreur else ""
    bilan.erreur = erreur
    journal(f"🎥 Fin du direct ({bilan.raison}) : {bilan.images} images, ≈ {bilan.jetons} jetons"
            + (f" — {erreur}" if erreur else ""))
    return bilan
