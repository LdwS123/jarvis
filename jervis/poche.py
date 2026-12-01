"""Steve sur ton téléphone : le même tableau de bord, et un bouton pour lui parler.

Rien n'est mis sur Internet. Tailscale relie ton téléphone à ton Mac par ton réseau privé (chiffré de bout en bout,
WireGuard) ; « tailscale serve » montre la page à tes seuls appareils, sur https://<ton-mac>.<ton-réseau>.ts.net,
avec un vrai certificat (sans lui, l'iPhone refuse le micro à une page). Le serveur, lui, reste sur 127.0.0.1.

Un téléphone entre une fois avec un code à 6 chiffres affiché sur le Mac (TELEPHONE_CODE_MIN minutes, ESSAIS
essais, une seule fois), puis garde un cookie : seule son empreinte (sha256) est rangée ici, dans telephones.json.

Ta voix : le téléphone l'enregistre en WAV 16 kHz (rien d'autre à décoder), l'envoie à ton Mac par ce tunnel, et
Whisper la transcrit sur le Mac, comme ta voix au micro. Elle ne passe par aucun service.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import hmac
import http.cookies
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
import wave
from pathlib import Path
from typing import Any, Awaitable, Callable

from . import config

COOKIE = "steve_tel"
COOKIE_AGE_S = 365 * 24 * 3600        # un an : tu ne retapes pas de code à chaque fois
ESSAIS = 5                            # mauvais codes avant qu'il ne vaille plus rien
APPAREILS_MAX = 8                     # au-delà, les plus anciens sont oubliés
FICHIER = config.ESPACE / "telephones.json"
TAILSCALE = ("/Applications/Tailscale.app/Contents/MacOS/Tailscale", "/opt/homebrew/bin/tailscale",
             "/usr/local/bin/tailscale")
AUDIO_MAX = int((config.TELEPHONE_PAROLE_MAX_S + 5) * config.SAMPLE_RATE * 2) + 1024  # WAV 16 bits mono, et l'en-tête

_verrou = threading.Lock()
_code: dict[str, Any] | None = None             # le code affiché sur le Mac : {"code", "jusqu_a", "essais"}
_nom: tuple[float, str | None] = (-1e9, None)   # le nom du Mac sur ton réseau Tailscale, et quand on l'a lu


# --- Tailscale ---------------------------------------------------------------------------------------------------

def tailscale() -> str | None:
    """Le programme tailscale : celui de l'app (App Store, site), ou de Homebrew."""
    for chemin in TAILSCALE:
        if os.access(chemin, os.X_OK):
            return chemin
    return shutil.which("tailscale")


def nom_sur_tailnet(rafraichir: bool = False) -> str | None:
    """« mac.tailnet.ts.net » (sans point final), relu au plus une fois par minute. None : Tailscale absent ou
    déconnecté. JERVIS_TELEPHONE_HOTE le donne à la main."""
    global _nom
    if config.TELEPHONE_HOTE.strip().lower() not in {"", "auto"}:
        return config.TELEPHONE_HOTE.strip().lower().rstrip(".")
    with _verrou:
        quand, nom = _nom
        if not rafraichir and time.monotonic() - quand < 60:
            return nom
    nom = None
    if programme := tailscale():
        try:
            sortie = subprocess.run([programme, "status", "--json"], capture_output=True, text=True, timeout=5).stdout
            nom = str(json.loads(sortie).get("Self", {}).get("DNSName") or "").strip().rstrip(".").lower() or None
        except (OSError, subprocess.SubprocessError, ValueError, AttributeError):
            nom = None
    with _verrou:
        _nom = (time.monotonic(), nom)
    return nom


def vient_du_telephone(hote: str) -> bool:
    """L'en-tête Host d'une requête passée par tailscale serve : le nom du Mac sur ton réseau (port 443 implicite)."""
    hote = hote.strip().lower().removesuffix(":443")
    return bool(config.TELEPHONE and hote and re.fullmatch(r"[a-z0-9.-]{3,253}", hote) and hote == nom_sur_tailnet())


def _sortie(e: subprocess.TimeoutExpired | subprocess.CompletedProcess) -> str:
    morceaux = [e.stdout, e.stderr]
    return "".join(m.decode(errors="replace") if isinstance(m, bytes) else (m or "") for m in morceaux)


def publier(port: int) -> dict[str, Any]:
    """Le bouton « Téléphone » du Mac : tailscale serve (ton réseau seulement, jamais funnel), puis un code neuf.
    {adresse, code, minutes, appareils} ; ou {erreur} (et {lien} quand Tailscale veut un clic pour activer HTTPS)."""
    if not config.TELEPHONE:
        return {"erreur": "L'accès depuis ton téléphone est coupé (JERVIS_TELEPHONE=non)."}
    programme = tailscale()
    if programme is None:
        return {"erreur": "Tailscale n'est pas installé sur ce Mac. Installe l'app Tailscale (Mac App Store), "
                          "connecte-toi, fais pareil sur ton téléphone, puis rappuie ici."}
    nom = nom_sur_tailnet(rafraichir=True)
    if nom is None:
        return {"erreur": "Tailscale n'est pas connecté sur ce Mac : ouvre l'app Tailscale, connecte-toi, puis "
                          "rappuie ici."}
    try:
        fait = subprocess.run([programme, "serve", "--bg", "--https=443", f"http://127.0.0.1:{port}"],
                              capture_output=True, text=True, timeout=15)
        sortie, ok = _sortie(fait), fait.returncode == 0
    except subprocess.TimeoutExpired as e:  # il attend qu'on active HTTPS sur ton réseau : il a donné le lien
        sortie, ok = _sortie(e), False
    except OSError as e:
        return {"erreur": f"tailscale ne s'est pas lancé ({e.strerror or e})."}
    if lien := re.search(r"https://login\.tailscale\.com/[\w/?=&.%-]+", sortie):
        return {"erreur": "Une seule fois : autorise HTTPS pour ton réseau Tailscale (le lien ci-dessous), puis "
                          "rappuie ici.", "lien": lien[0]}
    if not ok:
        return {"erreur": "tailscale serve a refusé : " + (" ".join(sortie.split())[:220] or "sans message")}
    return {"adresse": f"https://{nom}/", "code": nouveau_code(), "minutes": config.TELEPHONE_CODE_MIN,
            "appareils": len(_lire())}


def depublier() -> None:
    """Plus de page sur ton réseau (le bouton « Oublier mes téléphones »)."""
    if programme := tailscale():
        try:
            subprocess.run([programme, "serve", "--https=443", "off"], capture_output=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            pass


# --- Le code et les appareils connus -----------------------------------------------------------------------------

def nouveau_code() -> str:
    """Six chiffres, affichés sur le Mac seulement : l'ancien code ne vaut plus rien."""
    global _code
    code = f"{secrets.randbelow(10 ** 6):06d}"
    with _verrou:
        _code = {"code": code, "jusqu_a": time.monotonic() + config.TELEPHONE_CODE_MIN * 60, "essais": ESSAIS}
    return code


def essayer_code(code: str, appareil: str = "") -> str | None:
    """Le bon code, à temps : un jeton neuf pour le cookie de ce téléphone (le code ne resservira pas). Faux : un
    essai de moins, et au ESSAIS-ième le code ne vaut plus rien (on en redemande un sur le Mac)."""
    global _code
    code = re.sub(r"\D", "", str(code))[:6]
    with _verrou:
        attendu = _code
        if attendu is None or time.monotonic() > attendu["jusqu_a"]:
            _code = None
            return None
        if not hmac.compare_digest(code.encode(), attendu["code"].encode()):
            attendu["essais"] -= 1
            if attendu["essais"] <= 0:
                _code = None
            return None
        _code = None
    jeton = secrets.token_urlsafe(32)
    _ranger(empreinte(jeton), appareil)
    return jeton


def empreinte(jeton: str) -> str:
    return hashlib.sha256(jeton.encode()).hexdigest()


def _lire() -> list[dict[str, str]]:
    try:
        appareils = json.loads(FICHIER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [a for a in appareils if isinstance(a, dict) and isinstance(a.get("empreinte"), str)] \
        if isinstance(appareils, list) else []


def _ecrire(appareils: list[dict[str, str]]) -> None:
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    provisoire = FICHIER.with_suffix(".tmp")
    fd = os.open(provisoire, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # toi seul le lis
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(appareils, f, ensure_ascii=False, indent=1)
    os.replace(provisoire, FICHIER)


def _ranger(trace: str, appareil: str) -> None:
    with _verrou:
        appareils = _lire()[-(APPAREILS_MAX - 1):]
        appareils.append({"empreinte": trace, "depuis": f"{dt.date.today():%Y-%m-%d}", "appareil": appareil[:40]})
        _ecrire(appareils)


def jeton_du_cookie(entete: str) -> str:
    try:
        biscuits = http.cookies.SimpleCookie(entete or "")
    except http.cookies.CookieError:
        return ""
    return biscuits[COOKIE].value if COOKIE in biscuits else ""


def connu(entete_cookie: str) -> bool:
    """Ce téléphone a déjà donné le bon code (son cookie correspond à une empreinte rangée)."""
    jeton = jeton_du_cookie(entete_cookie)
    if not jeton or len(jeton) > 100:
        return False
    trace = empreinte(jeton)
    return any(hmac.compare_digest(trace, a["empreinte"]) for a in _lire())


def combien() -> int:
    return len(_lire())


def oublier() -> int:
    """Tous tes téléphones devront redonner un code. Renvoie combien il en connaissait."""
    with _verrou:
        n = len(_lire())
        _ecrire([])
    return n


def cookie(jeton: str) -> str:
    return f"{COOKIE}={jeton}; Path=/; Max-Age={COOKIE_AGE_S}; HttpOnly; Secure; SameSite=Strict"


def nom_appareil(agent: str) -> str:
    """« iPhone », « iPad », « Android » : juste de quoi les reconnaître, rien de plus."""
    for nom in ("iPhone", "iPad", "Android", "Macintosh", "Windows"):
        if nom in agent:
            return nom
    return "téléphone"


# --- Ta voix -----------------------------------------------------------------------------------------------------

def audio_du_wav(donnees: bytes):
    """Le WAV envoyé par la page : 16 kHz, mono, 16 bits, rien d'autre (la page l'a déjà converti). ValueError
    sinon, ou s'il dure plus de TELEPHONE_PAROLE_MAX_S secondes (avec un peu de marge)."""
    import numpy as np

    try:
        with wave.open(io.BytesIO(donnees), "rb") as f:
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, config.SAMPLE_RATE):
                raise ValueError("format")
            if f.getnframes() > (config.TELEPHONE_PAROLE_MAX_S + 5) * config.SAMPLE_RATE:
                raise ValueError("trop long")
            return np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16)
    except (wave.Error, EOFError) as e:
        raise ValueError("pas un WAV") from e


def _mots(audio) -> str:
    """Whisper, sur le Mac, 30 s à la fois (comme un message vocal iPhone)."""
    from . import stt
    pas = 30 * config.SAMPLE_RATE
    morceaux = [stt.transcrire_morceau(audio[debut:debut + pas])[0] for debut in range(0, len(audio), pas)]
    return " ".join(t for t in morceaux if t).strip()


TRANSCRIRE: Callable[[Any], str] = _mots   # (les tests le remplacent)


def transcrire(donnees: bytes) -> str:
    return TRANSCRIRE(audio_du_wav(donnees))


# --- Un seul endroit à la fois : quand tu lui parles sur ton téléphone, le Mac se tait -------------------------------
# Le micro du Mac t'entend aussi quand tu parles dans ton téléphone, puis entend sa réponse sortir du téléphone :
# sans ça, il te répondait deux fois, à voix haute sur le Mac et sur le téléphone. Tant que le téléphone t'écoute,
# attend sa réponse ou la lit, le Mac ne dit rien (il l'écrit dans le chat) et ne prend pas ce que son micro entend.

OCCUPE_MAX_S = 300.0   # le plus long qu'un téléphone puisse demander (une longue réponse lue)
FIN_S = 2.0            # après sa lecture : la fin du son du téléphone, encore dans la pièce
ATTENTE_S = 30.0       # ta demande est arrivée : le temps qu'il la prenne (sa réponse, elle, le tient occupé)
_occupe_jusqua = 0.0
_reponses = 0          # tes demandes du téléphone auxquelles il répond en ce moment
TAIRE_LE_MAC: Callable[[], None] | None = None   # branché par la boucle vocale : coupe sa voix sur le Mac


def au_telephone() -> bool:
    """Tu lui parles sur ton téléphone, ou il t'y répond : le Mac se tait et n'écoute pas son micro."""
    return config.TELEPHONE_MAC_MUET and (_reponses > 0 or time.monotonic() < _occupe_jusqua)


def telephone_occupe(etat: str, secondes: float = 0.0) -> bool:
    """Ce que fait ton téléphone : « ecoute » (le bouton pour parler est tenu : sa voix sur le Mac s'arrête),
    « attend » (ta demande est partie), « lit » (il lit sa réponse, pendant `secondes`), « fini ». Faux pour un état
    qu'il ne connaît pas."""
    global _occupe_jusqua
    maintenant = time.monotonic()
    if etat == "fini":
        _occupe_jusqua = maintenant + FIN_S
        return True
    duree = {"ecoute": config.TELEPHONE_PAROLE_MAX_S + 5, "attend": ATTENTE_S}.get(etat)
    if duree is None and etat == "lit":
        try:
            duree = min(max(float(secondes), 0.0), OCCUPE_MAX_S)
        except (TypeError, ValueError):
            return False
        if duree != duree:  # NaN
            return False
    if duree is None:
        return False
    _occupe_jusqua = max(_occupe_jusqua, maintenant + duree)
    if etat == "ecoute" and config.TELEPHONE_MAC_MUET and TAIRE_LE_MAC is not None:
        with contextlib.suppress(Exception):
            TAIRE_LE_MAC()
    return True


@contextlib.contextmanager
def reponse_au_telephone():
    """Pendant qu'il répond à une demande venue de ton téléphone (aussi longue soit-elle), puis TELEPHONE_APRES_S
    secondes : le temps que ton téléphone commence à la lire (il dira lui-même combien de temps)."""
    global _reponses, _occupe_jusqua
    _reponses += 1
    try:
        yield
    finally:
        _reponses -= 1
        _occupe_jusqua = time.monotonic() + config.TELEPHONE_APRES_S


# --- Sa voix, sur ton téléphone --------------------------------------------------------------------------------------

VOCAUX = Path(tempfile.gettempdir()) / "jervis-vocaux"   # les derniers vocaux faits (le téléphone les redemande)
VOCAUX_GARDES = 12
VOCAL_DELAI_S = 120.0
_verrou_vocal = threading.Lock()


async def _dire(texte: str, chemin: Path) -> bool:
    from . import tts
    return await tts.vocal_en_fichier(texte, chemin)


DIRE: Callable[[str, Path], Awaitable[bool]] = _dire   # (les tests le remplacent)


def a_dire(message: dict[str, Any] | None) -> str:
    """Ce que sa voix dit d'une bulle du chat : sa réponse finie, ou sa question (et comment y répondre). Rien pour
    le reste (tes messages, une réponse qui s'écrit encore). Une longue réponse : le début, puis « la suite est à
    l'écran », coupé au bout d'une phrase quand c'est possible."""
    if not message or not (texte := " ".join(str(message.get("texte", "")).split())):
        return ""
    if message.get("qui") == "question":
        return f"{texte} Réponds oui ou non à l'écran."
    if message.get("qui") != "steve" or not message.get("fini"):
        return ""
    if len(texte) <= config.TELEPHONE_VOCAL_MAX:
        return texte
    debut = texte[:config.TELEPHONE_VOCAL_MAX]
    fin = max(debut.rfind(". "), debut.rfind("! "), debut.rfind("? "), debut.rfind("\n"))
    debut = debut[:fin + 1] if fin > config.TELEPHONE_VOCAL_MAX // 3 else debut.rsplit(" ", 1)[0] + "…"
    return f"{debut} La suite est à l'écran."


def vocal(n: int) -> Path | None:
    """Le fichier audio (.m4a) de la bulle n, dit avec sa voix sur le Mac (fait une fois, puis gardé un moment).
    None : rien à dire, Steve n'écoute pas, ou sa voix n'a pas pu le dire (la page lit alors avec celle de
    l'iPhone). Rien ne sort du Mac : le fichier part seulement vers ton téléphone, par Tailscale."""
    from . import chat
    texte = a_dire(chat.MESSAGERIE.message(n))
    if not texte:
        return None
    chemin = VOCAUX / f"{n}-{hashlib.sha1(texte.encode()).hexdigest()[:10]}.m4a"
    with _verrou_vocal:  # une seule fabrication à la fois : le téléphone qui redemande attend la première
        if chemin.exists() and chemin.stat().st_size:
            return chemin
        VOCAUX.mkdir(mode=0o700, exist_ok=True)
        for vieux in sorted(VOCAUX.glob("*.m4a"), key=lambda f: f.stat().st_mtime)[:-VOCAUX_GARDES or None]:
            vieux.unlink(missing_ok=True)
        if not chat.MESSAGERIE.executer(DIRE(texte, chemin), VOCAL_DELAI_S):
            chemin.unlink(missing_ok=True)
            return None
        return chemin if chemin.exists() and chemin.stat().st_size else None


# --- L'icône de l'écran d'accueil ---------------------------------------------------------------------------------

_icone: bytes | None = None
# Sa marque : un « j » d'os sur fond d'encre, et son point, le voyant qui écoute, en orange signal. Aplats, une seule
# couleur d'accent : ni dégradé, ni halo, ni néon. Les mesures sont en fractions du carré (assets/logo.svg aussi).
ENCRE, OS, SIGNAL = (18, 18, 18), (243, 240, 232), (255, 91, 31)
_TRAIT = .125                        # l'épaisseur du « j »
_FUT_X, _FUT_HAUT = .645, .40        # le fût : son axe, son haut (coupé net)
_CROSSE = (.50, .60, .145)           # la crosse : le centre de son arc et son rayon (au milieu du trait)
_POINT = (.645, .255, .072)          # le point : un peu plus large que le trait, pour qu'il se lise comme un voyant


def _couverture(d: float) -> float:
    """La part du pixel couverte, d'après sa distance au bord en pixels (négative dedans) : l'anticrénelage."""
    return min(1.0, max(0.0, .5 - d))


def _distance_j(u: float, v: float) -> float:
    """La distance signée au « j » (sans son point), en fractions du carré."""
    import math
    demi = _TRAIT / 2
    cx, cy, r = _CROSSE
    fut_x, fut_y = abs(u - _FUT_X) - demi, max(_FUT_HAUT - v, v - cy - .006)  # le fût, qui mord à peine sur l'arc : pas de joint
    fut = math.hypot(max(fut_x, 0.0), max(fut_y, 0.0)) + min(max(fut_x, fut_y), 0.0)
    crosse = max(abs(math.hypot(u - cx, v - cy) - r) - demi, cy - v)       # le demi-anneau du bas, coupé net
    return min(fut, crosse)


def icone(cote: int = 180, mac: bool = False) -> bytes:
    """Sa marque en PNG (l'iPhone ne prend pas de SVG sur l'écran d'accueil), dessinée ici sans aucune bibliothèque.
    Pour l'iPhone, le carré plein (iOS l'arrondit lui-même) ; `mac` : la tuile arrondie de macOS, avec sa marge."""
    global _icone
    if _icone is not None and cote == 180 and not mac:
        return _icone
    import math
    import struct
    import zlib
    corps = cote * 824 / 1024 if mac else float(cote)    # la grille des icônes de macOS : 824 sur 1024
    marge, rayon = (cote - corps) / 2, (corps * .225 if mac else 0.0)
    pu, pv, pr = _POINT
    brut = bytearray()
    for y in range(cote):
        brut.append(0)  # pas de filtre PNG sur la ligne
        v = (y + .5 - marge) / corps
        for x in range(cote):
            u = (x + .5 - marge) / corps
            if mac:   # la tuile : un carré aux coins arrondis, en pixels
                qx, qy = abs(u - .5) * corps - (corps / 2 - rayon), abs(v - .5) * corps - (corps / 2 - rayon)
                tuile = _couverture(math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rayon)
                if tuile == 0:
                    brut.extend((0, 0, 0, 0))
                    continue
            else:
                tuile = 1.0
            px = ENCRE
            if .2 < u < .8 and .15 < v < .85:   # le « j » et son point ne sortent pas de là
                if (j := _couverture(_distance_j(u, v) * corps)) > 0:
                    px = tuple(e + (o - e) * j for e, o in zip(px, OS))
                if (point := _couverture((math.hypot(u - pu, v - pv) - pr) * corps)) > 0:
                    px = tuple(e + (o - e) * point for e, o in zip(px, SIGNAL))
            brut.extend((*(int(c + .5) for c in px), int(255 * tuile + .5)))

    def bloc(genre: bytes, donnees: bytes) -> bytes:
        return struct.pack(">I", len(donnees)) + genre + donnees + struct.pack(">I", zlib.crc32(genre + donnees))
    png = (b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", cote, cote, 8, 6, 0, 0, 0))
           + bloc(b"IDAT", zlib.compress(bytes(brut), 9)) + bloc(b"IEND", b""))
    if cote == 180 and not mac:
        _icone = png
    return png
