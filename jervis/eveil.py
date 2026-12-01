"""Ton Mac, d'un toucher sur le tableau de bord ou sur ton téléphone : le garder éveillé, le verrouiller, éteindre son
écran, son son et son volume, la musique (morceau précédent, lecture, suivant), le mode sombre, masquer les autres
apps, éjecter les disques, et depuis le téléphone voir son écran et passer du texte par son presse-papiers.

« Rester éveillé » : tu pars avec ton téléphone, le Mac reste allumé et joignable (Steve, ses agents, ton code qui
tourne, ta session à distance). C'est caffeinate, l'outil d'Apple : -i (pas de veille quand personne ne touche au
Mac), -s (pas de veille du tout tant qu'il est sur secteur), -m (le disque reste prêt). L'écran, lui, peut s'éteindre
(et se verrouiller) : rien ne s'affiche, tout tourne. Le choix survit à un redémarrage de Steve (eveil.json) ;
JERVIS_EVEIL_HEURES le coupe tout seul au bout de N heures (0 = quand tu l'éteins).

Ce que caffeinate ne peut pas faire : capot fermé, le Mac s'endort quand même (macOS l'impose), sauf sur secteur avec
un écran externe branché. Garde le capot ouvert, l'écran peut rester noir.

Voir l'écran : une photo de l'écran principal, réduite, qui ne va qu'à la page (jamais à Claude) et n'est pas gardée
sur le disque. Il faut autoriser Steve dans Réglages Système › Confidentialité › Enregistrement de l'écran (sinon
macOS ne montre que le fond d'écran). Le presse-papiers : du texte seulement, PRESSE_MAX caractères au plus.

Les commandes passent par LANCER, SORTIE, ENTREE et TUER, remplaçables dans les tests : rien ne touche au vrai Mac.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from . import config

FICHIER = config.DOSSIER / "eveil.json"   # {"voulu": …, "pid": …, "depuis": …, "jusqu_a": …}
_verrou = threading.Lock()
PAS_VOLUME = 10        # un toucher sur − ou + : 10 points de volume
PRESSE_MAX = 20_000    # caractères du presse-papiers, dans un sens comme dans l'autre
CAPTURE_COTE = 1600    # la photo de l'écran, réduite à ce nombre de pixels sur son plus grand côté
_UTF8 = {**os.environ, "LANG": "fr_FR.UTF-8", "LC_ALL": "fr_FR.UTF-8"}  # pbpaste / pbcopy gardent les accents


def _lancer(commande: list[str]) -> int:
    """Lance caffeinate à part (sa propre session) : il continue si Steve redémarre. Rend son numéro de processus."""
    return subprocess.Popen(commande, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True).pid


def _sortie(*commande: str) -> str:
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=8, env=_UTF8).stdout
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        return ""


def _entree(commande: list[str], texte: str) -> bool:
    """Donne `texte` à la commande (pbcopy). Vrai si elle a fini sans erreur."""
    try:
        return subprocess.run(commande, input=texte, text=True, capture_output=True, timeout=5, env=_UTF8).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _tuer(pid: int) -> None:
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        pass  # déjà fini


LANCER, SORTIE, ENTREE, TUER = _lancer, _sortie, _entree, _tuer


def _lire(fichier: Path | None = None) -> dict[str, Any]:
    try:
        d = json.loads((fichier or FICHIER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def _ecrire(d: dict[str, Any], fichier: Path | None = None) -> None:
    try:
        (fichier or FICHIER).write_text(json.dumps(d), encoding="utf-8")
    except OSError:
        pass


def _vivant(pid: Any) -> bool:
    """Le caffeinate qu'on a lancé tourne-t-il encore ? (Un numéro réutilisé par un autre programme ne compte pas.)"""
    return isinstance(pid, int) and pid > 0 and "caffeinate" in SORTIE("ps", "-p", str(pid), "-o", "comm=")


def _demarrer(duree_s: float | None) -> dict[str, Any]:
    commande = ["caffeinate", "-i", "-s", "-m"] + (["-t", str(max(1, int(duree_s)))] if duree_s else [])
    maintenant = time.time()
    d = {"voulu": True, "pid": LANCER(commande), "depuis": maintenant,
         "jusqu_a": maintenant + duree_s if duree_s else None}
    _ecrire(d)
    return d


def etat() -> dict[str, Any]:
    """Pour la page : {"eveille": vrai/faux, "depuis": horodatage, "jusqu_a": horodatage ou None}."""
    d = _lire()
    if d.get("voulu") and _vivant(d.get("pid")):
        return {"eveille": True, "depuis": d.get("depuis"), "jusqu_a": d.get("jusqu_a")}
    return {"eveille": False, "depuis": None, "jusqu_a": None}


def voulu() -> bool:
    """Tu l'as allumé ? Sans lancer de commande (le menu du Mac le demande trois fois par seconde)."""
    return bool(_lire().get("voulu"))


def rester_eveille(oui: bool | None = None) -> bool:
    """Allume (oui), éteint (non) ou bascule (None) « Rester éveillé ». Rend le nouvel état."""
    with _verrou:
        d = _lire()
        actuel = bool(d.get("voulu")) and _vivant(d.get("pid"))
        if oui is None:
            oui = not actuel
        if oui and not actuel:
            _demarrer(config.EVEIL_HEURES * 3600 if config.EVEIL_HEURES > 0 else None)
        elif not oui:
            if actuel:
                TUER(d["pid"])
            _ecrire({"voulu": False})
        return oui


def reprendre() -> bool:
    """Au démarrage de Steve : tu l'avais laissé éveillé et caffeinate s'est arrêté (le Mac a redémarré) ? On le
    relance pour le temps qui restait. Rend vrai s'il est éveillé en sortant d'ici."""
    with _verrou:
        d = _lire()
        if not d.get("voulu"):
            return False
        if _vivant(d.get("pid")):
            return True
        fin = d.get("jusqu_a")
        if isinstance(fin, (int, float)) and fin - time.time() < 60:  # le temps demandé est écoulé
            _ecrire({"voulu": False})
            return False
        reste = fin - time.time() if isinstance(fin, (int, float)) else None
        depuis = d.get("depuis")
        nouveau = _demarrer(reste)
        if isinstance(depuis, (int, float)):  # « éveillé depuis » garde l'heure où tu l'as allumé
            nouveau["depuis"] = depuis
            _ecrire(nouveau)
        return True


def eteindre_ecran() -> None:
    """L'écran s'éteint tout de suite (et se verrouille si ton Mac demande le mot de passe) ; rien d'autre ne s'arrête."""
    SORTIE("pmset", "displaysleepnow")


def son_coupe() -> bool | None:
    """Le son du Mac est-il coupé ? None si on ne sait pas le lire."""
    texte = SORTIE("osascript", "-e", "output muted of (get volume settings)").strip().lower()
    return True if texte == "true" else False if texte == "false" else None


def couper_son(oui: bool | None = None) -> bool | None:
    """Coupe (oui), rallume (non) ou bascule (None) le son du Mac. Rend le nouvel état, None si on ne sait pas."""
    if oui is None:
        actuel = son_coupe()
        if actuel is None:
            return None
        oui = not actuel
    SORTIE("osascript", "-e", f"set volume output muted {'true' if oui else 'false'}")
    return son_coupe()


def volume() -> int | None:
    """Le volume du Mac, de 0 à 100. None si on ne sait pas le lire (une sortie sans volume, un écran HDMI…)."""
    texte = SORTIE("osascript", "-e", "output volume of (get volume settings)").strip()
    return max(0, min(100, int(texte))) if texte.isdigit() else None


def changer_volume(pas: int) -> int | None:
    """Monte (pas > 0) ou baisse le volume ; monter rallume aussi le son s'il était coupé. Rend le nouveau volume."""
    actuel = volume()
    if actuel is None:
        return None
    nouveau = max(0, min(100, actuel + pas))
    SORTIE("osascript", "-e", f"set volume output volume {nouveau}")
    if pas > 0 and son_coupe():
        couper_son(False)
    return volume()


def verrouiller() -> None:
    """Verrouille le Mac (⌃⌘Q, comme le menu Pomme) et éteint l'écran ; tout continue de tourner derrière. Sans
    l'accessibilité, l'écran éteint verrouille quand même si ton Mac demande le mot de passe au réveil."""
    SORTIE("osascript", "-e", 'tell application "System Events" to keystroke "q" using {control down, command down}')
    SORTIE("pmset", "displaysleepnow")


# La musique : Spotify s'il est ouvert, sinon Musique, sinon rien (on n'ouvre pas d'app de loin). Le « run script »
# n'est compilé que si l'app tourne : un Mac sans Spotify ne voit jamais de « Où est Spotify ? ».
_ETATS_MUSIQUE = {"playing": "en lecture", "paused": "en pause", "stopped": "arrêtée"}
_GESTES_MUSIQUE = {"lecture-pause": "playpause", "suivant": "next track", "precedent": "previous track"}


def _lecteur() -> str | None:
    texte = SORTIE("osascript", "-e", 'if application "Spotify" is running then return "Spotify"',
                   "-e", 'if application "Music" is running then return "Music"', "-e", 'return ""').strip()
    return texte if texte in {"Spotify", "Music"} else None


def _demander_au_lecteur(appli: str, ordre: str) -> str:
    return SORTIE("osascript", "-e", f'run script "tell application \\"{appli}\\" to {ordre}"').strip()


def musique_etat() -> dict[str, str] | None:
    """{"appli": "Spotify", "etat": "en lecture"}, ou None si aucune app de musique n'est ouverte."""
    appli = _lecteur()
    if appli is None:
        return None
    etat = _demander_au_lecteur(appli, "return player state as text")
    return {"appli": "Musique" if appli == "Music" else appli, "etat": _ETATS_MUSIQUE.get(etat, "là")}


def musique(geste: str = "lecture-pause") -> dict[str, str] | None:
    """Lecture / pause (ou morceau suivant, précédent) dans l'app de musique ouverte. Rend son nouvel état, None sans musique."""
    appli = _lecteur()
    if appli is None or geste not in _GESTES_MUSIQUE:
        return None
    _demander_au_lecteur(appli, _GESTES_MUSIQUE[geste])
    return musique_etat()


def mode_sombre() -> bool:
    """Le Mac est-il en mode sombre ? Lu dans les préférences (defaults), sans piloter d'app : la page le lit souvent."""
    return SORTIE("defaults", "read", "-g", "AppleInterfaceStyle").strip().lower() == "dark"


def basculer_mode_sombre() -> bool:
    """Passe le Mac en mode sombre, ou en mode clair s'il l'était (Réglages Système › Apparence). Rend le nouvel état.
    La première fois, macOS demande si Steve peut piloter « System Events »."""
    SORTIE("osascript", "-e", 'tell application "System Events" to tell appearance preferences to set dark mode to not dark mode')
    return mode_sombre()


def masquer_les_autres() -> None:
    """Comme ⌥⌘H : masque toutes les apps sauf celle de devant (Steve, si tu touches le bouton sur le Mac). Rien n'est
    fermé ni perdu : un clic dans le Dock les ramène."""
    SORTIE("osascript", "-e", 'tell application "System Events" to set visible of '
                              '(every process whose visible is true and frontmost is false) to false')


def ejecter_disques() -> int | None:
    """Éjecte les clés, disques externes et images montées (ce que le Finder dit éjectable), avant de les débrancher.
    Rend combien il y en avait ; None si le Finder a refusé (un disque encore utilisé : il reste monté, rien n'est
    forcé)."""
    texte = SORTIE("osascript", "-e", 'tell application "Finder"\n'
                                      'set n to count of (every disk whose ejectable is true)\n'
                                      'if n > 0 then eject (every disk whose ejectable is true)\n'
                                      'return n\nend tell').strip()
    return int(texte) if texte.isdigit() else None


def presse_papiers() -> str:
    """Le texte du presse-papiers du Mac (vide s'il n'y a pas de texte : une image, un fichier), PRESSE_MAX au plus."""
    return SORTIE("pbpaste")[:PRESSE_MAX]


def vers_presse_papiers(texte: str) -> bool:
    """Met ce texte dans le presse-papiers du Mac (⌘V pour le coller). Faux s'il est vide ou trop long."""
    if not isinstance(texte, str) or not texte or len(texte) > PRESSE_MAX:
        return False
    return ENTREE(["pbcopy"], texte)


def capture_ecran() -> bytes | None:
    """Une photo de l'écran principal, en JPEG réduit, sans bruit d'appareil photo. Rien ne reste sur le disque.
    None si macOS n'a rien donné (le Mac dort, ou pas d'autorisation du tout)."""
    dossier = Path(tempfile.mkdtemp(prefix="jervis-ecran-"))
    image = dossier / "ecran.jpg"
    try:
        SORTIE("screencapture", "-x", "-m", "-t", "jpg", str(image))
        if not image.is_file() or image.stat().st_size == 0:
            return None
        SORTIE("sips", "-Z", str(CAPTURE_COTE), "-s", "formatOptions", "70", str(image))
        return image.read_bytes()
    except OSError:
        return None
    finally:
        image.unlink(missing_ok=True)
        try:
            dossier.rmdir()
        except OSError:
            pass
