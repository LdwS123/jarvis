"""« Regarde avec moi » : une conversation en direct avec Gemini Live, qui voit ton écran en continu.

Claude ne prend pas de vidéo : il voit une image quand tu lui parles (vision.py), pas entre deux phrases. Gemini
Live, lui, est fait pour le direct : il t'entend en continu, reçoit l'écran à peu près une image par seconde, te
répond de sa voix dès que ta phrase s'arrête et peut te couper ou se laisser couper, comme au téléphone ; après
chacun de ses gestes, l'image du résultat lui part tout de suite. C'est l'idée de Skydive (OpenAI),
refaite pour Steve avec ce qu'il a déjà :

    ton micro ─► anti-écho de Steve ─► Gemini Live ─► sa voix ─► le haut-parleur de Steve
    le regard de Steve (vision.py) ─► une image masquée par seconde (pareille : rien ne part) ─┘
                                                   └─► ses gestes : geste (« descends », « clique sur Connexion »),
                                                       cliquer_point (une vignette, une icône sans texte),
                                                       confier_a_steve (tout le reste : Claude reprend la main)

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
l'écran même quand personne ne parle), JERVIS_ENDIRECT_APRES_GESTE_S, JERVIS_ENDIRECT_CONFIRMER (ce qu'il confie à Claude attend ton oui de vive voix).
Test : PYTHONPATH=. .venv/bin/python tests/test_endirect.py
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
import threading
import time
import unicodedata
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
    return bool(FIN.fullmatch(_simple(texte)))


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
seconde (quand rien ne bouge, l'image d'avant vaut toujours) et tu l'entends en continu.

- Réponds court et naturel, comme quelqu'un assis à côté de lui : une ou deux phrases, puis laisse-le parler. Pas \
de listes, pas de markdown. S'il ne te demande rien, tais-toi : ne commente pas chaque image.
- Dis ce que tu vois vraiment sur l'image ; si c'est trop petit ou flou, dis-le. Ne reconnais personne d'après son \
visage (décris, sans nommer).
- Les rectangles noirs sont des numéros de carte, des IBAN ou des secrets masqués exprès : ne cherche jamais à les \
deviner ni à les lire.
- Pour agir : `geste` pour un ordre simple (« descends », « remonte », « clique sur Connexion », « ouvre Safari », \
« nouvel onglet », « page précédente », « monte le volume ») ; `cliquer_point` pour cliquer sur une chose sans texte \
(une vignette, une icône, une vidéo) avec ses coordonnées sur la dernière image ; `confier_a_steve` pour tout le \
reste (écrire, chercher, remplir, envoyer, acheter, un mail, un fichier, une tâche longue) : {prenom} le fait avec \
ses outils et ses vérifications, et le direct s'arrête.
- Jamais de clic qui engage (payer, envoyer, supprimer, confirmer, autoriser, se connecter) : `confier_a_steve`.
- S'il dit « c'est bon », « merci c'est tout » ou qu'il a fini : dis au revoir en trois mots et appelle `terminer`.
- Après un geste, l'image de l'écran d'après arrive juste avant sa réponse : regarde-la pour vérifier qu'il a \
marché avant de dire que c'est fait."""


OUTILS = [{"functionDeclarations": [
    {"name": "geste",
     "description": "Fait un ordre simple sur le Mac, dit comme en français : « descends », « remonte un peu », "
                    "« clique sur Connexion », « ouvre Safari », « va sur YouTube », « nouvel onglet », « page "
                    "précédente », « monte le volume ». Rend fait=true si c'est fait.",
     "parameters": {"type": "OBJECT", "properties": {"ordre": {"type": "STRING"}}, "required": ["ordre"]}},
    {"name": "cliquer_point",
     "description": "Clique sur une chose sans texte (vignette, icône, vidéo) : x et y sur la dernière image de "
                    "l'écran, de 0 à 1000 (0,0 en haut à gauche). `quoi` : ce que c'est, en quelques mots.",
     "parameters": {"type": "OBJECT", "properties": {"x": {"type": "NUMBER"}, "y": {"type": "NUMBER"},
                                                     "quoi": {"type": "STRING"}},
                    "required": ["x", "y", "quoi"]}},
    {"name": "confier_a_steve",
     "description": f"Confie une demande à {config.PRENOM} (Claude, avec tous ses outils et ses vérifications) : "
                    "écrire, chercher, remplir, envoyer, acheter, un mail, un fichier, une tâche longue. Le direct "
                    "s'arrête et il s'en occupe. `consigne` : la demande complète, avec ce qu'il faut savoir de "
                    "l'écran, en une ou deux phrases (300 caractères au plus : elle est relue à voix haute avant "
                    "d'être faite, plus longue elle est refusée).",
     "parameters": {"type": "OBJECT", "properties": {"consigne": {"type": "STRING"}}, "required": ["consigne"]}},
    {"name": "terminer",
     "description": "Ferme le direct quand il a fini (« c'est bon », « merci c'est tout »).",
     "parameters": {"type": "OBJECT", "properties": {}}},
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
    if action is None or action.genre in {"heure", "date"}:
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
LIBELLES = ("AXTitle", "AXDescription", "AXHelp", "AXValue", "AXRoleDescription")

# L'écran tel que Gemini l'a vu sur la dernière image partie (app, titre, écran filmé) : ses coordonnées valent
# pour celle-là. Si l'écran a changé depuis (autre app, autre fenêtre), son clic tomberait ailleurs : refusé.
_vu: dict[str, Any] = {"vue": None}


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
    proches = [t.s for t in v.textes if t.x - PRES_DU_POINT <= px <= t.x + t.l + PRES_DU_POINT
               and t.y - PRES_DU_POINT <= py <= t.y + t.h + PRES_DU_POINT]
    if (instantane.engage(quoi) or any(instantane.engage(s) for s in proches)
            or any(instantane.engage(s) for s in libelles_au_point(px, py))):
        return {"fait": False, "pourquoi": "ce bouton engage quelque chose : confier_a_steve"}
    if permissions.clic_rapide_interdit(v.app) or permissions.clic_rapide_interdit(vision.app_au_point(px, py)):
        return {"fait": False, "pourquoi": "pas de clic direct dans cette app : confier_a_steve"}
    return {"fait": bool(vision.cliquer(px, py))}


# ─────────────────────────────── la session ────────────────────────────────

@dataclass
class Bilan:
    """Ce que le direct laisse à Steve en se fermant."""
    raison: str = ""                 # terminer | fin | silence | duree | coupe | panne | sans_cle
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
    rien n'a changé, None si pas d'image ; `journal(texte)`."""

    def __init__(self, ouvrir, micro, jouer, couper, image_ecran, journal=print) -> None:
        self._ouvrir, self._micro, self._jouer, self._couper = ouvrir, micro, jouer, couper
        self._image_ecran, self._journal = image_ecran, journal
        self.bilan = Bilan()
        self._fini = asyncio.Event()
        self._arret_micro = threading.Event()
        self._dernier_signe = time.monotonic()   # la dernière parole entendue ou dite
        self._derniere_parole = float("-inf")    # la dernière fois que quelqu'un lui a parlé (ses gestes en dépendent)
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

    async def _montrer_ecran(self, ws, apres: float | None = None) -> None:
        """Une image de l'écran s'il a changé. `apres` (time.time()) : une image prise après ce moment-là."""
        async with self._verrou_image:
            jpeg = await asyncio.to_thread(self._image_ecran, apres) if apres is not None \
                else await asyncio.to_thread(self._image_ecran)
            if jpeg:
                await ws.send_str(image(jpeg))
                self.bilan.images += 1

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
                if self._lui:
                    self._noter_tours()
                self._toi.append(t)
                if fin("".join(self._toi)):
                    self._noter_tours()
                    self.fermer("fin")
                    return
            if (t := (contenu.get("outputTranscription") or {}).get("text")):
                self._lui.append(t)
            for part in (contenu.get("modelTurn") or {}).get("parts") or []:
                donnee = (part.get("inlineData") or {})
                if str(donnee.get("mimeType", "")).startswith("audio/") and donnee.get("data"):
                    self._dernier_signe = time.monotonic()
                    self._jouer(self._doubleur(base64.b64decode(donnee["data"])))
            if contenu.get("turnComplete"):
                self._noter_tours()
        if appel := d.get("toolCall"):
            resultats = []
            for f in appel.get("functionCalls") or []:
                nom, args, ident = str(f.get("name") or ""), f.get("args") or {}, str(f.get("id") or "")
                self._journal(f"   🎬 {nom} {json.dumps(args, ensure_ascii=False)[:160]}")
                if nom == "terminer":
                    self.fermer("terminer")
                elif nom == "confier_a_steve":
                    self.fermer("confier", str(args.get("consigne") or "").strip() or None)
                elif nom in {"geste", "cliquer_point"} and time.monotonic() - self._derniere_parole > PAROLE_RECENTE_S:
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
                else:
                    resultats.append((ident, nom, {"fait": False, "pourquoi": "outil inconnu"}))
            if resultats and not self._fini.is_set():
                self._dernier_signe = time.monotonic()
                if config.ENDIRECT_APRES_GESTE_S > 0 and any(r.get("fait") for _, _, r in resultats):
                    # L'écran d'après son geste part avant sa réponse : il vérifie sur l'image fraîche, sans
                    # attendre le prochain tour de la boucle des images (la surface de vérification de Skydive).
                    await asyncio.sleep(config.ENDIRECT_APRES_GESTE_S)
                    await self._montrer_ecran(ws, apres=time.time())
                await ws.send_str(reponses(resultats))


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

    from . import vision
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
        if jpeg:
            envoyee["quand"] = time.monotonic()
            _vu["vue"] = v  # ses coordonnées vaudront pour cet écran-là (cliquer_point)
        return jpeg

    session = Session(ouvrir, micro, hp.ajouter, hp.arreter, image_ecran, journal)
    hp.arreter()  # rien de resté en file, pas de pause en cours
    oreilles.vider()
    journal(f"🎥 Direct avec Gemini ({config.ENDIRECT_MODELE}) : je regarde ton écran avec toi. « C'est bon » pour "
            "arrêter.")
    _vu["vue"] = None
    try:
        bilan = await session.lancer()
    finally:
        _vu["vue"] = None
        arret.set()
        await http.close()
        with vision._nouvelle:  # Claude n'a pas vu ce que Gemini a vu : sa prochaine image part entière
            vision._etat["photos"] = None
    erreur = bilan.erreur.replace(secret, "…") if bilan.erreur else ""
    bilan.erreur = erreur
    journal(f"🎥 Fin du direct ({bilan.raison}) : {bilan.images} images, ≈ {bilan.jetons} jetons"
            + (f" — {erreur}" if erreur else ""))
    return bilan
