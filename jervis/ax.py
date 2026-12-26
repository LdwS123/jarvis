"""L'accessibilité de macOS (AXUIElement), appelée directement depuis Python : trouver un bouton d'une app par son
identifiant, appuyer dessus, sortir une fenêtre du Dock.

Pourquoi pas AppleScript (System Events) ? Fouiller une fenêtre entière (« entire contents ») y prend des secondes ;
ici c'est le même appel que fait VoiceOver, en quelques millisecondes. Il faut l'autorisation Réglages →
Confidentialité → Accessibilité pour « Jervis » (la même que pour piloter les apps). Hors macOS, ou sans
l'autorisation, tout renvoie None / False : rien ne plante.
"""

from __future__ import annotations

import ctypes
import re
import subprocess
from collections import deque
from typing import Callable, Iterator

_UTF8 = 0x08000100       # kCFStringEncodingUTF8
_ax = _cf = None
_vrai = _faux = None
_TYPES: dict[str, int] = {}


def _bibliotheques():
    global _ax, _cf, _vrai, _faux
    if _ax is None:
        ax = ctypes.CDLL("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
        cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        p = ctypes.c_void_p
        ax.AXIsProcessTrusted.restype = ctypes.c_bool
        ax.AXUIElementCreateApplication.argtypes = [ctypes.c_int32]
        ax.AXUIElementCreateApplication.restype = p
        ax.AXUIElementCopyAttributeValue.argtypes = [p, p, ctypes.POINTER(p)]
        ax.AXUIElementCopyAttributeValue.restype = ctypes.c_int32
        ax.AXUIElementSetAttributeValue.argtypes = [p, p, p]
        ax.AXUIElementSetAttributeValue.restype = ctypes.c_int32
        ax.AXUIElementPerformAction.argtypes = [p, p]
        ax.AXUIElementPerformAction.restype = ctypes.c_int32
        ax.AXUIElementSetMessagingTimeout.argtypes = [p, ctypes.c_float]
        ax.AXUIElementSetMessagingTimeout.restype = ctypes.c_int32
        ax.AXUIElementCopyMultipleAttributeValues.argtypes = [p, p, ctypes.c_uint32, ctypes.POINTER(p)]
        ax.AXUIElementCopyMultipleAttributeValues.restype = ctypes.c_int32
        ax.AXUIElementGetTypeID.restype = ctypes.c_ulong
        ax.AXValueGetTypeID.restype = ctypes.c_ulong
        ax.AXValueGetType.argtypes = [p]
        ax.AXValueGetType.restype = ctypes.c_uint32
        ax.AXValueGetValue.argtypes = [p, ctypes.c_uint32, p]
        ax.AXValueGetValue.restype = ctypes.c_bool
        cf.CFURLGetTypeID.restype = ctypes.c_ulong
        cf.CFURLGetString.argtypes = [p]
        cf.CFURLGetString.restype = p
        cf.CFArrayCreate.argtypes = [p, p, ctypes.c_long, p]
        cf.CFArrayCreate.restype = p
        cf.CFStringCreateWithCString.argtypes = [p, ctypes.c_char_p, ctypes.c_uint32]
        cf.CFStringCreateWithCString.restype = p
        cf.CFStringGetCString.argtypes = [p, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
        cf.CFStringGetCString.restype = ctypes.c_bool
        cf.CFArrayGetCount.argtypes = [p]
        cf.CFArrayGetCount.restype = ctypes.c_long
        cf.CFArrayGetValueAtIndex.argtypes = [p, ctypes.c_long]
        cf.CFArrayGetValueAtIndex.restype = p
        cf.CFGetTypeID.argtypes = [p]
        cf.CFGetTypeID.restype = ctypes.c_ulong
        cf.CFNumberGetValue.argtypes = [p, ctypes.c_long, p]
        cf.CFNumberGetValue.restype = ctypes.c_bool
        for nom in ("CFStringGetTypeID", "CFArrayGetTypeID", "CFBooleanGetTypeID", "CFNumberGetTypeID"):
            getattr(cf, nom).restype = ctypes.c_ulong
            _TYPES[nom] = getattr(cf, nom)()
        cf.CFRetain.argtypes = [p]
        cf.CFRetain.restype = p
        cf.CFRelease.argtypes = [p]
        cf.CFEqual.argtypes = [p, p]
        cf.CFEqual.restype = ctypes.c_bool
        _vrai = p.in_dll(cf, "kCFBooleanTrue")
        _faux = p.in_dll(cf, "kCFBooleanFalse")
        _ax, _cf = ax, cf
    return _ax, _cf


def _cle(texte: str):
    _, cf = _bibliotheques()
    return cf.CFStringCreateWithCString(None, texte.encode("utf-8"), _UTF8)


def _en_texte(ref, octets: int = 2048) -> str | None:
    _, cf = _bibliotheques()
    if not ref or cf.CFGetTypeID(ref) != _TYPES["CFStringGetTypeID"]:
        return None
    tampon = ctypes.create_string_buffer(octets)
    return tampon.value.decode("utf-8", "replace") if cf.CFStringGetCString(ref, tampon, len(tampon), _UTF8) else None


class Element:
    """Un élément d'interface (une app, une fenêtre, un bouton). Libéré quand Python l'oublie."""

    def __init__(self, ref, garder: bool = False) -> None:
        _, cf = _bibliotheques()
        self.ref = cf.CFRetain(ref) if garder else ref

    def __del__(self) -> None:
        if self.ref and _cf is not None:
            _cf.CFRelease(self.ref)
            self.ref = None

    def __eq__(self, autre: object) -> bool:
        """Le même élément à l'écran (deux lectures du même bouton sont égales ; le bouton d'une autre
        discussion, non)."""
        return isinstance(autre, Element) and bool(self.ref and autre.ref) and bool(_cf.CFEqual(self.ref, autre.ref))

    __hash__ = None  # type: ignore[assignment]

    def _copier(self, attribut: str):
        ax, cf = _bibliotheques()
        cle, valeur = _cle(attribut), ctypes.c_void_p()
        try:
            erreur = ax.AXUIElementCopyAttributeValue(self.ref, cle, ctypes.byref(valeur))
        finally:
            cf.CFRelease(cle)
        return valeur.value if erreur == 0 else None

    def texte(self, attribut: str) -> str | None:
        """AXIdentifier, AXRole, AXDescription, AXTitle… (None si l'élément ne l'a pas)."""
        ref = self._copier(attribut)
        try:
            return _en_texte(ref)
        finally:
            if ref:
                _cf.CFRelease(ref)

    def adresse(self, attribut: str = "AXURL") -> str | None:
        """L'adresse d'une page web ou d'un lien (macOS la range à part des textes)."""
        ref = self._copier(attribut)
        if not ref:
            return None
        try:
            if _cf.CFGetTypeID(ref) != _cf.CFURLGetTypeID():
                return None
            return _en_texte(_cf.CFURLGetString(ref), 16384)   # à lui : rien à libérer
        finally:
            _cf.CFRelease(ref)

    def booleen(self, attribut: str) -> bool | None:
        ref = self._copier(attribut)
        if not ref:
            return None
        try:
            return ref == _vrai.value if _cf.CFGetTypeID(ref) == _TYPES["CFBooleanGetTypeID"] else None
        finally:
            _cf.CFRelease(ref)

    def nombre(self, attribut: str) -> int | None:
        """AXValue d'une case à cocher (0, 1, 2 pour « mixte »), d'un curseur… (None si ce n'est pas un nombre)."""
        ref = self._copier(attribut)
        if not ref:
            return None
        try:
            if _cf.CFGetTypeID(ref) == _TYPES["CFBooleanGetTypeID"]:
                return int(ref == _vrai.value)
            if _cf.CFGetTypeID(ref) != _TYPES["CFNumberGetTypeID"]:
                return None
            valeur = ctypes.c_int64()
            return int(valeur.value) if _cf.CFNumberGetValue(ref, 4, ctypes.byref(valeur)) else None  # kCFNumberSInt64Type
        finally:
            _cf.CFRelease(ref)

    def liste(self, attribut: str) -> list["Element"]:
        """AXChildren, AXWindows… : les éléments, chacun gardé pour lui."""
        ref = self._copier(attribut)
        if not ref:
            return []
        try:
            if _cf.CFGetTypeID(ref) != _TYPES["CFArrayGetTypeID"]:
                return []
            return [Element(_cf.CFArrayGetValueAtIndex(ref, i), garder=True) for i in range(_cf.CFArrayGetCount(ref))]
        finally:
            _cf.CFRelease(ref)

    def parent(self) -> "Element | None":
        """L'élément qui le contient (l'icône → son bouton), ou None."""
        return self.element("AXParent")

    def element(self, attribut: str) -> "Element | None":
        """AXParent, AXFocusedWindow, AXFocusedUIElement… : l'élément, ou None."""
        ref = self._copier(attribut)
        if not ref:
            return None
        if _cf.CFGetTypeID(ref) != _ax.AXUIElementGetTypeID():
            _cf.CFRelease(ref)
            return None
        return Element(ref)

    def cadre(self) -> tuple[float, float, float, float] | None:
        """(x, y, largeur, hauteur) de l'élément à l'écran, en points, lu maintenant. None : il n'en a pas (ou plus)."""
        valeurs = self.plusieurs(("AXPosition", "AXSize"))
        return _cadre(valeurs.get("AXPosition"), valeurs.get("AXSize"))

    def plusieurs(self, attributs: tuple[str, ...]) -> dict[str, object]:
        """Plusieurs attributs en un seul aller-retour vers l'app (c'est l'aller-retour qui coûte, pas l'attribut) :
        {nom: texte | booléen | nombre | (x, y) | [Element]}, sans ceux que l'élément n'a pas. Ce que lit le parcours
        d'une fenêtre entière (reperes.py) : cinq fois moins d'allers-retours qu'un attribut à la fois."""
        ax, cf = _bibliotheques()
        cles = [_cle(a) for a in attributs]
        tableau = sortie = None
        try:
            ptrs = (ctypes.c_void_p * len(cles))(*cles)
            tableau = cf.CFArrayCreate(None, ptrs, len(cles), _rappels_tableau())
            valeurs = ctypes.c_void_p()
            if not tableau or ax.AXUIElementCopyMultipleAttributeValues(self.ref, tableau, 0,
                                                                        ctypes.byref(valeurs)) != 0:
                return {}
            sortie = valeurs.value
            if not sortie or cf.CFGetTypeID(sortie) != _TYPES["CFArrayGetTypeID"]:
                return {}
            lu: dict[str, object] = {}
            for i, nom in enumerate(attributs[:cf.CFArrayGetCount(sortie)]):
                if (v := _valeur(cf.CFArrayGetValueAtIndex(sortie, i))) is not None:
                    lu[nom] = v
            return lu
        finally:
            for c in cles:
                cf.CFRelease(c)
            if tableau:
                cf.CFRelease(tableau)
            if sortie:
                cf.CFRelease(sortie)

    def mettre(self, attribut: str, oui: bool) -> bool:
        ax, cf = _bibliotheques()
        cle = _cle(attribut)
        try:
            return ax.AXUIElementSetAttributeValue(self.ref, cle, (_vrai if oui else _faux).value) == 0
        finally:
            cf.CFRelease(cle)

    def mettre_texte(self, attribut: str, texte: str) -> bool:
        """Écrit un texte dans le champ (AXValue d'une zone de texte ou d'une recherche). Vrai si l'app l'a pris."""
        ax, cf = _bibliotheques()
        cle, valeur = _cle(attribut), _cle(texte)
        try:
            return bool(valeur) and ax.AXUIElementSetAttributeValue(self.ref, cle, valeur) == 0
        finally:
            cf.CFRelease(cle)
            if valeur:
                cf.CFRelease(valeur)

    def appuyer(self) -> bool:
        ax, cf = _bibliotheques()
        cle = _cle("AXPress")
        try:
            return ax.AXUIElementPerformAction(self.ref, cle) == 0
        finally:
            cf.CFRelease(cle)


class _Paire(ctypes.Structure):
    _fields_ = [("a", ctypes.c_double), ("b", ctypes.c_double)]   # CGPoint (x, y) ou CGSize (largeur, hauteur)


_AX_POINT, _AX_TAILLE = 1, 2   # kAXValueCGPointType, kAXValueCGSizeType


def _rappels_tableau():
    ax, cf = _bibliotheques()
    if "rappels" not in _TYPES:
        _TYPES["rappels"] = ctypes.addressof(ctypes.c_char.in_dll(cf, "kCFTypeArrayCallBacks"))
    return _TYPES["rappels"]


def _valeur(ref) -> object | None:
    """Une valeur prêtée par macOS (non gardée) → texte, booléen, nombre, (a, b) ou liste d'Element."""
    ax, cf = _bibliotheques()
    if not ref:
        return None
    genre = cf.CFGetTypeID(ref)
    if genre == _TYPES["CFStringGetTypeID"]:
        return _en_texte(ref)
    if genre == _TYPES["CFBooleanGetTypeID"]:
        return ref == _vrai.value
    if genre == _TYPES["CFNumberGetTypeID"]:
        n = ctypes.c_int64()
        return int(n.value) if cf.CFNumberGetValue(ref, 4, ctypes.byref(n)) else None
    if genre == ax.AXUIElementGetTypeID():
        return Element(ref, garder=True)
    if genre == ax.AXValueGetTypeID():
        sorte = ax.AXValueGetType(ref)
        paire = _Paire()
        if sorte in (_AX_POINT, _AX_TAILLE) and ax.AXValueGetValue(ref, sorte, ctypes.byref(paire)):
            return (paire.a, paire.b)
        return None   # kAXValueAXErrorType : l'élément n'a pas cet attribut
    if genre == _TYPES["CFArrayGetTypeID"]:
        return [Element(e, garder=True) for i in range(cf.CFArrayGetCount(ref))
                if (e := cf.CFArrayGetValueAtIndex(ref, i)) and cf.CFGetTypeID(e) == ax.AXUIElementGetTypeID()]
    return None


def _cadre(position, taille) -> tuple[float, float, float, float] | None:
    if not (isinstance(position, tuple) and isinstance(taille, tuple)):
        return None
    return (float(position[0]), float(position[1]), float(taille[0]), float(taille[1]))


def autorise() -> bool:
    """macOS laisse-t-il ce programme lire et piloter les autres apps (Accessibilité) ?"""
    try:
        ax, _ = _bibliotheques()
        return bool(ax.AXIsProcessTrusted())
    except Exception:
        return False


def pid_de(processus: str) -> int | None:
    """Le pid de l'app (son nom de processus exact : « WhatsApp »), ou None si elle ne tourne pas."""
    try:
        sortie = subprocess.run(["pgrep", "-x", processus], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    pids = [int(p) for p in sortie.split() if p.isdigit()]
    return min(pids) if pids else None


def pid_devant() -> int | None:
    """Le pid de l'app au premier plan, ou None si macOS ne répond pas."""
    try:
        asn = subprocess.run(["lsappinfo", "front"], capture_output=True, text=True, timeout=5).stdout.strip()
        sortie = subprocess.run(["lsappinfo", "info", "-only", "pid", asn], capture_output=True, text=True,
                                timeout=5).stdout if asn else ""
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'"pid"\s*=\s*(\d+)', sortie)
    return int(m.group(1)) if m else None


def application(pid: int, patience: float = 2.0) -> Element | None:
    try:
        ax, _ = _bibliotheques()
    except Exception:
        return None
    ref = ax.AXUIElementCreateApplication(pid)
    if not ref:
        return None
    ax.AXUIElementSetMessagingTimeout(ref, patience)  # une app qui ne répond plus ne bloque pas Steve
    return Element(ref)


def element_au_point(x: float, y: float, patience: float = 1.0) -> Element | None:
    """L'élément d'interface sous le point (x, y) de l'écran, en points (None : pas d'autorisation, rien là)."""
    try:
        ax, _ = _bibliotheques()
        p = ctypes.c_void_p
        ax.AXUIElementCreateSystemWide.restype = p
        ax.AXUIElementCopyElementAtPosition.argtypes = [p, ctypes.c_float, ctypes.c_float, ctypes.POINTER(p)]
        ax.AXUIElementCopyElementAtPosition.restype = ctypes.c_int32
    except Exception:
        return None
    systeme = ax.AXUIElementCreateSystemWide()
    if not systeme:
        return None
    tout = Element(systeme)
    ax.AXUIElementSetMessagingTimeout(tout.ref, patience)
    trouve = ctypes.c_void_p()
    if ax.AXUIElementCopyElementAtPosition(tout.ref, float(x), float(y), ctypes.byref(trouve)) != 0 or not trouve.value:
        return None
    return Element(trouve.value)


ENTREE = 36  # kVK_Return
_cg = None


def _graphiques():
    global _cg
    if _cg is None:
        cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
        p = ctypes.c_void_p
        cg.CGEventCreateKeyboardEvent.argtypes = [p, ctypes.c_uint16, ctypes.c_bool]
        cg.CGEventCreateKeyboardEvent.restype = p
        cg.CGEventKeyboardSetUnicodeString.argtypes = [p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_uint16)]
        cg.CGEventPostToPid.argtypes = [ctypes.c_int32, p]
        # Sans ces types, ctypes passe le pointeur de l'événement comme un entier de 32 bits : adresse tronquée, Steve plantait
        # (segfault dans SLEventSetFlags) à chaque Cmd+V.
        cg.CGEventSetFlags.argtypes = [p, ctypes.c_uint64]
        cg.CGEventSetFlags.restype = None
        _cg = cg
    return _cg


def taper(pid: int, texte: str = "", entree: bool = False) -> bool:
    """Tape `texte` (puis Entrée si demandé) dans l'app `pid`, et seulement elle : les touches lui sont remises
    directement, elles ne passent pas par l'app qui est devant. Vrai si tout a été remis."""
    try:
        cg, (_, cf) = _graphiques(), _bibliotheques()
    except Exception:
        return False
    unites = texte.encode("utf-16-le")
    morceaux = [unites[i:i + 40] for i in range(0, len(unites), 40)]  # 20 caractères par touche au plus (macOS)
    for morceau in morceaux:
        tampon = (ctypes.c_uint16 * (len(morceau) // 2)).from_buffer_copy(morceau)
        for bas in (True, False):
            evenement = cg.CGEventCreateKeyboardEvent(None, 0, bas)
            if not evenement:
                return False
            cg.CGEventKeyboardSetUnicodeString(evenement, len(tampon), tampon)
            cg.CGEventPostToPid(pid, evenement)
            cf.CFRelease(evenement)
    if entree:
        for bas in (True, False):
            evenement = cg.CGEventCreateKeyboardEvent(None, ENTREE, bas)
            if not evenement:
                return False
            cg.CGEventPostToPid(pid, evenement)
            cf.CFRelease(evenement)
    return True


def coller(pid: int) -> bool:
    """Cmd+V remis à l'app `pid` seule."""
    try:
        cg, (_, cf) = _graphiques(), _bibliotheques()
    except Exception:
        return False
    for bas in (True, False):
        e = cg.CGEventCreateKeyboardEvent(None, 9, bas)  # kVK_ANSI_V
        if not e:
            return False
        cg.CGEventSetFlags(e, 0x100000)  # commande
        cg.CGEventPostToPid(pid, e)
        cf.CFRelease(e)
    return True


def raccourci(pid: int, touche: int, drapeaux: int = 0) -> bool:
    """Une touche (code virtuel macOS) avec ses modificateurs (CGEventFlags : ⌘ 0x100000, ⇧ 0x20000, ⌥ 0x80000,
    ⌃ 0x40000), remise à l'app `pid` seule : ⌘W, ⌘L, Entrée, Échap, une flèche…"""
    try:
        cg, (_, cf) = _graphiques(), _bibliotheques()
    except Exception:
        return False
    for bas in (True, False):
        e = cg.CGEventCreateKeyboardEvent(None, touche, bas)
        if not e:
            return False
        cg.CGEventSetFlags(e, drapeaux)
        cg.CGEventPostToPid(pid, e)
        cf.CFRelease(e)
    return True


def parcourir(racine: Element, profondeur: int = 40, maxi: int = 6000) -> Iterator[Element]:
    """Tous les éléments sous `racine`, en largeur (les boutons de la barre du bas sont vite trouvés)."""
    file: deque[tuple[Element, int]] = deque([(racine, 0)])
    vus = 0
    while file and vus < maxi:
        element, niveau = file.popleft()
        vus += 1
        yield element
        if niveau < profondeur:
            file.extend((e, niveau + 1) for e in element.liste("AXChildren"))


def trouver(racine: Element, identifiant: str | None = None,
            condition: Callable[[Element], bool] | None = None) -> Element | None:
    """Le premier élément qui a cet AXIdentifier (ou qui remplit `condition`)."""
    for element in parcourir(racine):
        if identifiant is not None and element.texte("AXIdentifier") == identifiant:
            return element
        if condition is not None and condition(element):
            return element
    return None


# Ce que montre la page de l'onglet devant dans Chrome, lu comme VoiceOver le lit : c'est le code du Mac qui le lit,
# pas Claude (attente.py y guette un CAPTCHA, comptes.py un code reçu par mail). Rien n'est tapé, rien n'est cliqué.
_TEXTE_DE = {"AXStaticText": ("AXValue",), "AXHeading": ("AXTitle", "AXDescription"),
             "AXCheckBox": ("AXTitle", "AXDescription"), "AXButton": ("AXTitle", "AXDescription"),
             "AXLink": ("AXTitle", "AXDescription"), "AXWebArea": ("AXTitle", "AXDescription"),
             "AXGroup": ("AXTitle", "AXDescription"), "AXImage": ("AXDescription", "AXTitle"),
             "AXTextField": ("AXTitle", "AXDescription", "AXPlaceholderValue")}   # un champ : son nom, jamais ce qui y est tapé


def _dans_l_ordre(racine: Element, profondeur: int, maxi: int) -> Iterator[Element]:
    """Comme parcourir, mais dans l'ordre de lecture (en profondeur) : un texte suit celui qui le précède à l'écran."""
    pile: list[tuple[Element, int]] = [(racine, 0)]
    vus = 0
    while pile and vus < maxi:
        element, niveau = pile.pop()
        vus += 1
        yield element
        if niveau < profondeur:
            pile.extend((e, niveau + 1) for e in reversed(element.liste("AXChildren")))


def page_devant(processus: str = "Google Chrome", maxi: int = 9000) -> list[tuple[str, str, str, int | None]] | None:
    """[(rôle, sous-rôle, texte, valeur d'une case)] de la page affichée dans la fenêtre devant de l'app, dans l'ordre
    de lecture. None si l'app ne tourne pas, n'a pas de page devant, ou que macOS refuse (Accessibilité)."""
    pid = pid_de(processus)
    return page_de(pid, maxi) if pid else None


def page_de(pid: int, maxi: int = 9000) -> list[tuple[str, str, str, int | None]] | None:
    """page_devant, pour un programme précis."""
    lue = page_et_adresse(pid, maxi, sinon_premiere=False)
    return lue[1] if lue else None


def page_et_adresse(pid: int, maxi: int = 9000, sinon_premiere: bool = True,
                    ) -> tuple[str | None, list[tuple[str, str, str, int | None]]] | None:
    """(l'adresse de la page, ce qu'elle montre), lus dans la même page. `sinon_premiere` : aucune fenêtre n'est la
    principale (l'app est derrière) ? La première fait l'affaire."""
    if not autorise() or (app := application(pid)) is None:
        return None
    app.mettre("AXManualAccessibility", True)   # Chrome ne bâtit l'arbre de ses pages que si on le lui demande
    fenetres = app.liste("AXWindows")
    fenetre = next((w for w in fenetres if w.booleen("AXMain")), fenetres[0] if sinon_premiere and fenetres else None)
    page = fenetre and trouver(fenetre, condition=lambda e: e.texte("AXRole") == "AXWebArea")
    if not page:
        return None
    elements = []
    for e in _dans_l_ordre(page, 60, maxi):
        role = e.texte("AXRole") or ""
        texte = next((t for a in _TEXTE_DE.get(role, ()) if (t := (e.texte(a) or "").strip())), "")
        sous_role = e.texte("AXSubrole") or ""
        if texte or sous_role == "AXSecureTextField" or role == "AXCheckBox":
            elements.append((role, sous_role, texte, e.nombre("AXValue") if role == "AXCheckBox" else None))
    return page.adresse(), elements
