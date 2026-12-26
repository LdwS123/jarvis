"""Les repères du direct (reperes.py) : un numéro par bouton, dans l'ordre de lecture, dessiné sur l'image ; la
liste dite à Gemini ; les onglets de Chrome lus sans jeton ni numéro.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_reperes.py

Rien n'est lu pour de vrai : ni accessibilité, ni Chrome ; les éléments sont des faux.
"""

import io
import os
import threading
from pathlib import Path

threading.Timer(60, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import config, reperes  # noqa: E402
from jervis.reperes import Repere  # noqa: E402
from jervis.vision import Texte, Vue  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}\n", flush=True)
    else:
        print(f"✅ {nom}", flush=True)


# ── choisir : un numéro par chose, dans l'ordre de lecture, les commandes d'abord ──
b = [Repere(0, "AXButton", "Droite", 500, 10, 40, 20, rang=0),
     Repere(0, "AXButton", "Gauche", 10, 12, 40, 20, rang=0),     # même ligne (à 2 points près) : avant « Droite »
     Repere(0, "AXLink", "Lien du bouton", 11, 12, 40, 20, rang=1),  # le lien qui entoure « Gauche » : le même
     Repere(0, "AXButton", "Bas", 10, 400, 40, 20, rang=0),
     Repere(0, "texte", "Un texte", 200, 200, 60, 12, rang=2)]
g = reperes.choisir(b, 10)
verifier("un seul numéro par chose", [r.nom for r in g], ["Gauche", "Droite", "Un texte", "Bas"])
verifier("numérotés de 1 à n dans l'ordre de lecture", [r.n for r in g], [1, 2, 3, 4])
g = reperes.choisir(b, 2)
verifier("au plus `maxi`, les commandes d'abord", sorted(r.nom for r in g), ["Droite", "Gauche"])
verifier("rien : rien", reperes.choisir([], 5), [])

# ── un texte lu dans un bouton ne fait pas un second numéro, et donne son nom au bouton sans nom ──
v = Vue(0, "Safari", [Texte("Fermer", 102, 102, 30, 10), Texte("Un long paragraphe " * 5, 10, 300, 400, 12),
                      Texte("Crêpes", 600, 600, 50, 10), Texte("4970 1012 3456 7890", 600, 700, 120, 10)],
        "YouTube", 1, (0.0, 0.0, 1512.0, 982.0))
bouton = Repere(0, "AXButton", "", 100, 100, 40, 20, rang=0)
lus = reperes._par_lecture(v, [bouton])
verifier("textes courts hors des boutons seulement", [r.nom for r in lus], ["Crêpes", "4970 1012 3456 7890"])
reperes._nommer([bouton, *lus], v)
verifier("le bouton sans nom prend le texte lu dedans", bouton.nom, "Fermer")
verifier("un long numéro lu : masqué", "3456" in lus[1].nom, False)
champ = Repere(0, "AXTextField", "", 600, 600, 100, 20, rang=0)
reperes._nommer([champ], v)
verifier("un champ ne prend jamais ce qui est tapé dedans", champ.nom, "")

# ── pour : coupé par le réglage ; relu seulement si les témoins ont bougé ──
config.ENDIRECT_REPERES = False
verifier("JERVIS_ENDIRECT_REPERES=non : aucun numéro", reperes.pour(v), [])
config.ENDIRECT_REPERES = True


class FauxElement:
    def __init__(self, cadre):
        self.cadre_ = cadre

    def cadre(self):
        return self.cadre_


parcours: list = []
el = FauxElement((100.0, 100.0, 40.0, 20.0))
vrai_parcours = reperes._par_accessibilite
reperes._par_accessibilite = lambda v, budget: parcours.append(1) or [Repere(0, "AXButton", "Fermer", 100, 100, 40,
                                                                             20, element=el, rang=0)]
reperes.oublier()
r1 = reperes.pour(v)
r2 = reperes.pour(v)
verifier("rien n'a bougé : l'accessibilité n'est lue qu'une fois", len(parcours), 1)
verifier("…les mêmes numéros", [(r.n, r.nom) for r in r1], [(r.n, r.nom) for r in r2])
el.cadre_ = (100.0, 160.0, 40.0, 20.0)   # la page a défilé
reperes.pour(v)
verifier("la page a défilé : relue", len(parcours), 2)
v.titre = "Gmail"
el.cadre_ = (100.0, 100.0, 40.0, 20.0)
reperes.pour(v)
verifier("autre fenêtre : relue", len(parcours), 3)
reperes._par_accessibilite = vrai_parcours
reperes.oublier()

# ── dessiner : des numéros sur l'image, même taille ; rien à dessiner : l'image telle quelle ──
try:
    from PIL import Image
except ImportError:
    Image = None
if Image is not None:
    tampon = io.BytesIO()
    Image.new("RGB", (756, 491), (40, 40, 40)).save(tampon, "JPEG")
    jpeg = tampon.getvalue()
    dessin = reperes.dessiner(jpeg, g, (0.0, 0.0, 1512.0, 982.0))
    verifier("l'image a changé (les numéros dessus)", dessin != jpeg, True)
    img = Image.open(io.BytesIO(dessin))
    verifier("…même taille", img.size, (756, 491))
    px = img.convert("RGB").getpixel((7, 7))   # l'étiquette du 1, en haut à gauche de « Gauche » (10, 12 pt)
    verifier("…une étiquette jaune", px[0] > 200 and px[1] > 170 and px[2] < 90, True)
verifier("sans repères : telle quelle", reperes.dessiner(b"JPEG", [], (0, 0, 1, 1)), b"JPEG")
verifier("sans écran : telle quelle", reperes.dessiner(b"JPEG", g, None), b"JPEG")
verifier("rien : rien", reperes.dessiner(b"", g, (0, 0, 1, 1)), b"")

# ── la liste dite à Gemini ──
g = reperes.choisir([Repere(0, "AXButton", "Nouvel onglet", 10, 10, 20, 20, rang=0),
                     Repere(0, "AXRadioButton", "YouTube", 60, 10, 80, 20, rang=0),
                     Repere(0, "AXTextField", "", 10, 60, 200, 20, rang=0)], 10)
verifier("la liste", reperes.liste(g), "1 Nouvel onglet (bouton) · 2 YouTube (onglet) · 3 … (champ)")
verifier("coupée au-delà de maxi", reperes.liste(g, 10), "1 Nouvel o…")

# ── les onglets de Chrome ──
o = reperes.lire_onglets("2\nhttps://www.youtube.com/watch?v=abc&t=3#x\nGmail\nYouTube - Recette\n")
verifier("onglets lus", o, {"onglet_actif": 2, "adresse": "https://www.youtube.com/watch",
                            "onglets": ["Gmail", "YouTube - Recette"]})
verifier("Chrome fermé : rien", reperes.lire_onglets(""), {})
verifier("réponse bizarre : rien", reperes.lire_onglets("erreur\nx"), {})

# ── Pillow : ImageMath jamais (GHSA-rr9w-vmjp-9cg9 : une image piégée y fait planter Python ; sans correctif en 13.0.0) ──
code = sorted((Path(__file__).resolve().parent.parent / "jervis").rglob("*.py"))
verifier("le code de Steve est bien lu", len(code) > 50, True)
verifier("ImageMath nulle part", [f.name for f in code if "ImageMath" in f.read_text(encoding="utf-8")], [])

print(f"\n{'✅' if not echecs else '❌'} repères : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
