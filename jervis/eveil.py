"""Ton Mac, d'un toucher sur le tableau de bord ou sur ton téléphone : le garder éveillé, éteindre son écran, couper
son son.

« Rester éveillé » : tu pars avec ton téléphone, le Mac reste allumé et joignable (Steve, ses agents, ton code qui
tourne, ta session à distance). C'est caffeinate, l'outil d'Apple : -i (pas de veille quand personne ne touche au
Mac), -s (pas de veille du tout tant qu'il est sur secteur), -m (le disque reste prêt). L'écran, lui, peut s'éteindre
(et se verrouiller) : rien ne s'affiche, tout tourne. Le choix survit à un redémarrage de Steve (eveil.json) ;
JERVIS_EVEIL_HEURES le coupe tout seul au bout de N heures (0 = quand tu l'éteins).

Ce que caffeinate ne peut pas faire : capot fermé, le Mac s'endort quand même (macOS l'impose), sauf sur secteur avec
un écran externe branché. Garde le capot ouvert, l'écran peut rester noir.

Les commandes passent par LANCER, SORTIE et TUER, remplaçables dans les tests : rien ne touche au vrai Mac.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

from . import config

FICHIER = config.DOSSIER / "eveil.json"   # {"voulu": …, "pid": …, "depuis": …, "jusqu_a": …}
_verrou = threading.Lock()


def _lancer(commande: list[str]) -> int:
    """Lance caffeinate à part (sa propre session) : il continue si Steve redémarre. Rend son numéro de processus."""
    return subprocess.Popen(commande, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True).pid


def _sortie(*commande: str) -> str:
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def _tuer(pid: int) -> None:
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        pass  # déjà fini


LANCER, SORTIE, TUER = _lancer, _sortie, _tuer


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
