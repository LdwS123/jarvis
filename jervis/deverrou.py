"""Déverrouiller ton Mac depuis ton téléphone, avec ton mot de passe, quand tu n'es pas devant.

Le chemin du mot de passe est le plus court possible : tu le tapes sur ta page Steve, sur ton téléphone appairé
(tailscale serve, chiffré, jamais par Internet) ; le serveur du tableau le reçoit et ce module le tape aussitôt sur
l'écran de verrouillage, touche par touche, dans le processus de Steve (ni ligne de commande, ni fichier, ni
presse-papiers). Il n'est jamais écrit nulle part, jamais noté dans le journal, jamais montré à Claude : Steve
(le modèle) ne le voit pas, ne peut pas le demander et ne peut pas lancer ce déverrouillage lui-même.

Gardes : il ne tape que si le Mac est verrouillé, regardé juste avant (jamais ton mot de passe dans une autre app) ;
DEVERROUILLER_ESSAIS essais au plus par quart d'heure (macOS ralentit après les erreurs, on ne le pousse pas) ;
chaque déverrouillage (réussi ou non, sans le mot de passe) est noté dans jervis.log.

Réglages : JERVIS_DEVERROUILLER=non pour couper ; JERVIS_DEVERROUILLER_ESSAIS (3).
"""

from __future__ import annotations

import asyncio
import ctypes
import time
from typing import Any, Callable

from . import attente, config

_FENETRE_S = 15 * 60
_ESSAIS: list[float] = []          # les derniers essais (heures monotones), pour la limite
_RETOUR = 36                       # kVK_Return
_HID = 0                           # kCGHIDEventTap : comme un vrai clavier


def _cg():
    cg = ctypes.CDLL("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
    cg.CGEventCreateKeyboardEvent.restype = ctypes.c_void_p
    cg.CGEventCreateKeyboardEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint16, ctypes.c_bool]
    cg.CGEventKeyboardSetUnicodeString.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_uint16)]
    cg.CGEventPost.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
    cg.CFRelease.argtypes = [ctypes.c_void_p]
    return cg


def peut_taper() -> bool:
    """macOS laisse-t-il Steve taper au clavier (Réglages Système → Confidentialité → Accessibilité) ?"""
    try:
        cg = _cg()
        cg.CGPreflightPostEventAccess.restype = ctypes.c_bool
        return bool(cg.CGPreflightPostEventAccess())
    except (OSError, AttributeError):
        return False


def _taper_vrai(texte: str) -> bool:
    """Tape `texte` puis Entrée, comme un clavier. Le texte ne quitte pas ce processus."""
    try:
        cg = _cg()
        for car in texte:
            unites = car.encode("utf-16-le")
            tampon = (ctypes.c_uint16 * (len(unites) // 2)).from_buffer_copy(unites)
            for appuye in (True, False):
                ev = cg.CGEventCreateKeyboardEvent(None, 0, appuye)
                if not ev:
                    return False
                cg.CGEventKeyboardSetUnicodeString(ev, len(tampon), tampon)
                cg.CGEventPost(_HID, ev)
                cg.CFRelease(ev)
            time.sleep(0.012)
        for appuye in (True, False):
            ev = cg.CGEventCreateKeyboardEvent(None, _RETOUR, appuye)
            if not ev:
                return False
            cg.CGEventPost(_HID, ev)
            cg.CFRelease(ev)
        return True
    except (OSError, AttributeError):
        return False


TAPER: Callable[[str], bool] = _taper_vrai     # remplaçables dans les tests
PEUT_TAPER: Callable[[], bool] = peut_taper
ATTENDRE = asyncio.sleep


def _noter(texte: str) -> None:
    print(f"   🔓 {texte}", flush=True)   # jervis.log : la trace, jamais le mot de passe


async def deverrouiller(mot_de_passe: Any, appareil: str = "ton téléphone") -> dict[str, Any]:
    """Tape ton mot de passe sur l'écran de verrouillage. {"ok": bool, "message": phrase pour ta page}."""
    if not config.DEVERROUILLER:
        return {"ok": False, "message": "Le déverrouillage depuis ton téléphone est coupé (Réglages)."}
    if not isinstance(mot_de_passe, str) or not mot_de_passe or len(mot_de_passe) > 256 or "\n" in mot_de_passe:
        return {"ok": False, "message": "Tape ton mot de passe (une ligne)."}
    if not await attente.ecran_verrouille():
        return {"ok": True, "message": "Ton Mac est déjà déverrouillé."}
    maintenant = time.monotonic()
    _ESSAIS[:] = [t for t in _ESSAIS if maintenant - t < _FENETRE_S]
    if len(_ESSAIS) >= max(1, config.DEVERROUILLER_ESSAIS):
        attendre = int((_FENETRE_S - (maintenant - _ESSAIS[0])) // 60) + 1
        return {"ok": False, "message": f"Trop d'essais : réessaie dans {attendre} min (macOS bloque après plusieurs "
                                        "erreurs, on ne le pousse pas)."}
    if not PEUT_TAPER():
        return {"ok": False, "message": "macOS ne laisse pas encore Steve taper au clavier : sur le Mac, Réglages "
                                        "Système → Confidentialité et sécurité → Accessibilité, coche Steve."}
    _ESSAIS.append(maintenant)
    await attente.LANCER("/usr/bin/caffeinate", "-u", "-t", "3")   # l'écran s'allume, le champ du mot de passe vient
    await ATTENDRE(1.5)
    if not await attente.ecran_verrouille():   # regardé juste avant de taper : jamais dans une autre app
        return {"ok": True, "message": "Ton Mac est déjà déverrouillé."}
    tape = await asyncio.to_thread(TAPER, mot_de_passe)
    if not tape:
        _noter(f"Déverrouillage depuis {appareil} : impossible de taper.")
        return {"ok": False, "message": "Je n'ai pas pu taper sur l'écran de verrouillage."}
    for _ in range(16):
        await ATTENDRE(0.5)
        if not await attente.ecran_verrouille():
            _noter(f"Mac déverrouillé depuis {appareil}.")
            return {"ok": True, "message": "Mac déverrouillé ✓ Pense à le reverrouiller d'ici quand tu as fini."}
    _noter(f"Déverrouillage depuis {appareil} : toujours verrouillé (mot de passe refusé ?).")
    return {"ok": False, "message": "Toujours verrouillé : mot de passe refusé, ou macOS demande Touch ID ou un "
                                    "autre compte. Rien n'a été gardé."}
