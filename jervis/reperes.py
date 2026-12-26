"""Les repères du direct : chaque bouton, lien, onglet ou champ visible reçoit un numéro dessiné sur l'image que
Gemini reçoit, et il clique « le 12 » au lieu de deviner des coordonnées.

C'est la méthode « Set-of-Mark » (Yang et al., Microsoft, 2023) : un modèle qui voit une image vise mal un point au
pixel près, mais lit très bien un numéro posé sur la chose. Les agents d'ordinateur qui marchent font pareil
(UFO de Microsoft : l'arbre d'accessibilité de Windows + des numéros ; OmniParser : l'écran découpé en éléments
numérotés ; Vimium dans le navigateur : des lettres sur chaque lien). Ici les éléments viennent de l'accessibilité
de macOS (ax.py : la même source que VoiceOver, au point près), complétée par les textes que lit le regard
(vision.py) pour les apps qui se décrivent mal. Le numéro garde l'élément lui-même : au moment du clic, sa place
est relue, il ne tombe pas à côté si la page a bougé entre-temps.

Rien ne sort du Mac ici : les repères sont lus et dessinés en local ; seule l'image (déjà envoyée au direct) les
porte, avec les mêmes masques (numéros de carte, secrets passés au noir) que sans eux.
"""

from __future__ import annotations

import io
import re
import time
from collections import deque
from dataclasses import dataclass
from typing import Any

from . import chrome, config

# Ce qu'on peut viser. Rang 0 : les commandes (boutons, onglets, champs) passent avant les liens (rang 1), puis les
# textes lus à l'écran (rang 2) quand il reste de la place.
CLIQUABLES = {"AXButton": 0, "AXRadioButton": 0, "AXTab": 0, "AXCheckBox": 0, "AXPopUpButton": 0,
              "AXMenuButton": 0, "AXDisclosureTriangle": 0, "AXTextField": 0, "AXTextArea": 0, "AXComboBox": 0,
              "AXSearchField": 0, "AXSlider": 0, "AXMenuItem": 0, "AXLink": 1}
CHAMPS = {"AXTextField", "AXTextArea", "AXComboBox", "AXSearchField"}
ROLES_DITS = {"AXButton": "bouton", "AXRadioButton": "onglet", "AXTab": "onglet", "AXCheckBox": "case",
              "AXPopUpButton": "menu", "AXMenuButton": "menu", "AXDisclosureTriangle": "flèche",
              "AXTextField": "champ", "AXTextArea": "champ", "AXComboBox": "champ", "AXSearchField": "recherche",
              "AXSlider": "curseur", "AXMenuItem": "menu", "AXLink": "lien", "texte": "texte"}
ATTRIBUTS = ("AXRole", "AXSubrole", "AXPosition", "AXSize", "AXTitle", "AXDescription", "AXPlaceholderValue",
             "AXHelp", "AXChildren")
NOMS = ("AXTitle", "AXDescription", "AXPlaceholderValue", "AXHelp")   # jamais AXValue : ce qui est tapé dans un champ
NOEUDS_MAX = 4000       # éléments lus au plus par parcours (une page web en a des milliers)
PROFONDEUR_MAX = 60
TAILLE_MIN = 6.0        # points : plus petit, ce n'est pas une chose qu'on vise
PART_MAX = 0.3          # un « bouton » qui couvre plus de 30 % de l'écran est un conteneur (le lecteur vidéo entier)
TEXTE_MAX = 40          # un texte lu plus long n'est pas un bouton (un paragraphe, une description)
BOUGE_PT = 2.0          # un repère relu à moins de 2 points de sa place n'a pas bougé


@dataclass
class Repere:
    n: int                       # le numéro dessiné (1, 2, 3…)
    role: str                    # AXButton, AXLink… ou « texte » (lu par le regard)
    nom: str                     # ce qu'il dit (masqué : numéros longs et secrets en •••)
    x: float                     # sa place à l'écran, en points
    y: float
    l: float
    h: float
    element: Any = None          # ax.Element : relu au moment du clic
    rang: int = 2

    @property
    def centre(self) -> tuple[float, float]:
        return self.x + self.l / 2, self.y + self.h / 2

    def dit(self) -> str:
        """« 12 Fermer (bouton) » : ce qui part dans la liste donnée à Gemini avec l'état de l'écran."""
        return f"{self.n} {self.nom or '…'} ({ROLES_DITS.get(self.role, 'élément')})"


def _croise(cadre: tuple[float, float, float, float], zone: tuple[float, float, float, float] | None) -> bool:
    if zone is None:
        return True
    x, y, l, h = cadre
    zx, zy, zl, zh = zone
    return x < zx + zl and x + l > zx and y < zy + zh and y + h > zy


def _taille_ok(l: float, h: float, zone: tuple[float, float, float, float] | None) -> bool:
    if l < TAILLE_MIN or h < TAILLE_MIN:
        return False
    return zone is None or l * h <= PART_MAX * zone[2] * zone[3]


def _dedans(px: float, py: float, r: Repere) -> bool:
    return r.x <= px <= r.x + r.l and r.y <= py <= r.y + r.h


def _recouvre(a: Repere, b: Repere) -> float:
    """La part de la plus petite des deux boîtes couverte par l'autre (0 : à part ; 1 : l'une dans l'autre)."""
    l = min(a.x + a.l, b.x + b.l) - max(a.x, b.x)
    h = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
    if l <= 0 or h <= 0:
        return 0.0
    return l * h / max(1e-6, min(a.l * a.h, b.l * b.h))


def _propre(texte: str) -> str:
    from . import vision
    return vision._propre(" ".join(texte.split()))[:60]


def choisir(candidats: list[Repere], maxi: int) -> list[Repere]:
    """Les repères gardés, numérotés dans l'ordre de lecture (de haut en bas, puis de gauche à droite) : les
    commandes d'abord, un seul numéro par chose (un bouton et le lien qui l'entoure ne font qu'un), `maxi` au plus."""
    gardes: list[Repere] = []
    for c in sorted(candidats, key=lambda r: (r.rang, r.y, r.x)):
        if len(gardes) >= maxi:
            break
        if any(_recouvre(c, g) > 0.7 for g in gardes):
            continue
        gardes.append(c)
    gardes.sort(key=lambda r: (round(r.y / 12), r.x))
    for i, r in enumerate(gardes, 1):
        r.n = i
    return gardes


def _par_accessibilite(v, budget_s: float) -> list[Repere]:
    """Les choses qu'on peut viser dans la fenêtre devant, lues par l'accessibilité, en largeur (la barre d'onglets
    et la barre d'adresse d'abord), sans descendre dans ce qui est hors de l'écran filmé, `budget_s` au plus."""
    from . import ax
    if not ax.autorise() or not (pid := ax.pid_devant()) or (app := ax.application(pid, patience=0.5)) is None:
        return []
    app.mettre("AXManualAccessibility", True)   # Chrome et les apps Electron ne bâtissent leur arbre que sur demande
    fenetre = app.element("AXFocusedWindow") or app.element("AXMainWindow")
    if fenetre is None:
        return []
    fin = time.monotonic() + budget_s
    file: deque = deque([(fenetre, 0)])
    trouves: list[Repere] = []
    vus = 0
    while file and vus < NOEUDS_MAX and time.monotonic() < fin:
        element, niveau = file.popleft()
        vus += 1
        d = element.plusieurs(ATTRIBUTS)
        role = str(d.get("AXRole") or "")
        cadre = ax._cadre(d.get("AXPosition"), d.get("AXSize"))
        if cadre and cadre[2] > 0 and cadre[3] > 0 and not _croise(cadre, v.ecran):
            continue   # hors de l'écran (plus bas dans la page) : ni lui ni ce qu'il contient
        if role in CLIQUABLES:
            if cadre and _taille_ok(cadre[2], cadre[3], v.ecran):
                nom = next((t for a in NOMS if isinstance(t := d.get(a), str) and t.strip()), "")
                trouves.append(Repere(0, role, nom, *cadre, element=element, rang=CLIQUABLES[role]))
                continue   # ce qu'il contient (son icône, son texte) ne se vise pas à part
        if niveau < PROFONDEUR_MAX:
            file.extend((e, niveau + 1) for e in d.get("AXChildren") or [])
    return trouves


def _par_lecture(v, deja: list[Repere]) -> list[Repere]:
    """Les textes courts lus à l'écran qui ne sont dans aucun élément trouvé : pour les apps qui se décrivent mal."""
    return [Repere(0, "texte", t.s, t.x, t.y, t.l, t.h, rang=2) for t in v.textes
            if len(t.s) <= TEXTE_MAX and t.s.strip() and _taille_ok(max(t.l, TAILLE_MIN), max(t.h, TAILLE_MIN), v.ecran)
            and not any(_dedans(t.x + t.l / 2, t.y + t.h / 2, r) for r in deja)]


def _nommer(reperes: list[Repere], v) -> None:
    """Un élément sans nom prend le texte lu à l'écran dedans (un lien de page web : son texte). Jamais pour un
    champ : ce qui est lu dedans, c'est ce qui y est tapé. Tout passe par les masques."""
    for r in reperes:
        if not r.nom and r.role not in CHAMPS:
            dedans = [t.s for t in v.textes if _dedans(t.x + t.l / 2, t.y + t.h / 2, r)]
            r.nom = " ".join(dedans[:2])
        r.nom = _propre(r.nom)


def _toujours_la(reperes: list[Repere], v) -> bool:
    """Les repères d'avant valent-ils encore ? Quelques éléments relus (trois allers-retours, pas un parcours) : s'ils
    n'ont pas bougé, la page n'a pas défilé, une vidéo qui joue ne fait pas tout relire chaque seconde."""
    temoins = [r for r in reperes if r.element is not None][:3]
    if not temoins:
        return False
    for r in temoins:
        cadre = r.element.cadre()
        if cadre is None or abs(cadre[0] - r.x) > BOUGE_PT or abs(cadre[1] - r.y) > BOUGE_PT:
            return False
    return True


_dernier: dict[str, Any] = {"cle": None, "reperes": []}


def pour(v) -> list[Repere]:
    """Les repères de l'écran `v` (une Vue du regard). [] si coupé (JERVIS_ENDIRECT_REPERES=non) ou rien trouvé."""
    if v is None or not config.ENDIRECT_REPERES:
        return []
    cle = (v.app, v.titre, v.ecran)
    if _dernier["cle"] == cle and _toujours_la(_dernier["reperes"], v):
        gardes = [r for r in _dernier["reperes"] if r.element is not None]
    else:
        try:
            gardes = _par_accessibilite(v, config.ENDIRECT_REPERES_S)
        except Exception:
            gardes = []
    candidats = [Repere(0, r.role, r.nom, r.x, r.y, r.l, r.h, element=r.element, rang=r.rang) for r in gardes]
    candidats += _par_lecture(v, candidats)
    _nommer(candidats, v)
    choisis = choisir(candidats, config.ENDIRECT_REPERES_MAX)
    _dernier["cle"], _dernier["reperes"] = cle, choisis
    return choisis


def oublier() -> None:
    _dernier["cle"], _dernier["reperes"] = None, []


# ─────────────────────────────── le dessin ────────────────────────────────

FOND = (255, 214, 0)       # jaune vif : se lit sur le clair comme sur le sombre
TRAIT = (255, 214, 0)
ENCRE = (0, 0, 0)


def dessiner(jpeg: bytes, reperes: list[Repere], ecran: tuple[float, float, float, float] | None) -> bytes:
    """L'image avec, sur chaque repère, un cadre fin et son numéro en étiquette en haut à gauche. L'image telle
    quelle si rien à dessiner ou si Pillow manque."""
    if not jpeg or not reperes or ecran is None:
        return jpeg
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return jpeg
    ox, oy, l, h = ecran
    img = Image.open(io.BytesIO(jpeg)).convert("RGB")
    ex, ey = img.width / l, img.height / h
    dessin = ImageDraw.Draw(img)
    taille = max(11, round(img.width / 95))
    try:
        police = ImageFont.load_default(size=taille)
    except TypeError:  # Pillow d'avant 10.1
        police = ImageFont.load_default()
    for r in reperes:
        x0, y0 = (r.x - ox) * ex, (r.y - oy) * ey
        x1, y1 = x0 + r.l * ex, y0 + r.h * ey
        dessin.rectangle([x0, y0, x1, y1], outline=TRAIT, width=1)
        etiquette = str(r.n)
        largeur = dessin.textlength(etiquette, font=police) + 4
        ex0 = min(max(0.0, x0), img.width - largeur)
        ey0 = min(max(0.0, y0), img.height - taille - 2)
        dessin.rectangle([ex0, ey0, ex0 + largeur, ey0 + taille + 2], fill=FOND)
        dessin.text((ex0 + 2, ey0), etiquette, fill=ENCRE, font=police)
    sortie = io.BytesIO()
    img.save(sortie, "JPEG", quality=80)
    return sortie.getvalue()


def liste(reperes: list[Repere], maxi: int = 1500) -> str:
    """« 1 Nouvel onglet (bouton) · 2 YouTube (onglet) · … » : la liste donnée à Gemini après chaque action."""
    texte = " · ".join(r.dit() for r in reperes)
    return texte if len(texte) <= maxi else texte[:maxi] + "…"


# ─────────────────────────────── l'état de Chrome ────────────────────────────────

_ONGLETS = """
if application "Google Chrome" is not running then return ""
tell application "Google Chrome"
  if (count of windows) = 0 then return ""
  set w to front window
  set actif to id of active tab of w
  set rang to 0
  set n to 0
  set titres to ""
  repeat with t in tabs of w
    set n to n + 1
    if (id of t) = actif then set rang to n
    set titres to titres & linefeed & (title of t)
  end repeat
  return (rang as text) & linefeed & (URL of active tab of w) & titres
end tell
"""


def lire_onglets(sortie: str) -> dict[str, Any]:
    """La réponse d'AppleScript → {"onglet_actif": n, "adresse": …, "onglets": [titres]}."""
    lignes = sortie.strip("\n").split("\n")
    if len(lignes) < 2 or not lignes[0].strip().isdigit():
        return {}
    titres = [_propre(t)[:50] for t in lignes[2:]][:20]
    return {"onglet_actif": int(lignes[0]), "adresse": _propre(re.sub(r"[?#].*", "", lignes[1]))[:120],
            "onglets": titres}


def onglets_chrome() -> dict[str, Any]:
    """Les onglets de la fenêtre devant de ton Chrome (titres), l'actif et son adresse (sans ce qui suit « ? » : pas
    de jeton ni d'identifiant de session). {} si Chrome n'est pas ouvert ou ne répond pas."""
    import subprocess
    try:
        sortie = subprocess.run(["osascript", "-e", chrome.script(_ONGLETS)], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    return lire_onglets(sortie)
