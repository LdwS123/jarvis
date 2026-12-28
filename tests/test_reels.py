"""Teste ses reels (jervis/reels.py) : lire un pack, voir ses défauts un par un, les conflits entre packs, le suivi, la
caption copiée. Des packs inventés, dans un dossier jetable ; ni le vrai presse-papiers, ni les vrais packs.

    .venv/bin/python tests/test_reels.py
"""

import asyncio
import os
import tempfile
import threading
from pathlib import Path

threading.Timer(60, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import brain, eveil, fond, outils, reels, sauvegarde  # noqa: E402
from jervis.permissions import Decision, est_lecture, lit_dehors, politique  # noqa: E402

J = "mcp__jervis__"
TMP = Path(tempfile.mkdtemp(prefix="jervis-test-reels-"))
reels.DOSSIER, reels.FICHIER = TMP, TMP / "reels.json"
colles: list[str] = []
eveil.ENTREE = lambda commande, texte: colles.append(texte) or True

echecs, total = [], 0


def verifier(nom, obtenu, attendu):
    global total
    total += 1
    ok = obtenu == attendu
    print(("✅" if ok else "❌"), nom, "" if ok else f"→ {obtenu!r} au lieu de {attendu!r}", flush=True)
    if not ok:
        echecs.append(nom)


def appeler(outil, **args):
    r = asyncio.run(outil.handler(args))
    return r["content"][0]["text"], r.get("is_error", False)


BON = """# Reel {n:02} : {titre}

- **Format :** une minute, avec un `# dièse` dans le texte
- **Mot-clé ManyChat :** {mot}
- **Page :** https://exemple.test/{page}/

## Textes à l'écran
- Hook (dès la première image) : {titre}
- Fin : Comment “{mot}” for all resources!

## Caption

```
Comment {mot} and I'll send you everything.

# Une ligne de la caption, pas un titre
Please comment on this one, it's café time 🚀

#un #deux #trois #quatre #cinq
```

## Message ManyChat

```
Here you go: https://exemple.test/{page}
```
"""


def poser(nom, texte=None, quand=1000, **champs):
    chemin = TMP / f"{nom}.md"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    valeurs = {"n": 1, "titre": f"Titre de {nom}", "mot": "ALPHA", "page": "alpha"} | champs
    chemin.write_text(BON.format(**valeurs) if texte is None else texte, encoding="utf-8")
    os.utime(chemin, (quand, quand))
    return chemin


def defauts(texte):
    p = reels.lire_pack(poser("essai/un", texte))
    (TMP / "essai/un.md").unlink()
    return reels.defauts(p) if p else None


print("— Lire un pack")
verifier("aucun pack : il le dit, sans erreur", appeler(reels.mes_reels), ("Aucun pack de reel dans espace/.", False))
p = reels.lire_pack(poser("lot1/reel01", titre="Three robots"))
verifier("mot-clé, page, numéro, lot", (p.mot_cle, p.page, p.numero, p.lot), ("ALPHA", "https://exemple.test/alpha/", 1, "lot1"))
verifier("la caption entière, avec son « # » et sans les ```", (p.caption.startswith("Comment ALPHA"), "pas un titre" in p.caption,
         p.caption.endswith("#cinq"), "```" in p.caption), (True, True, True, False))
verifier("le DM", p.dm, "Here you go: https://exemple.test/alpha")
verifier("un bon pack n'a aucun défaut (« comment on this » n'est pas un mot-clé)", reels.defauts(p), [])
SIMPLE = ("# Caption et DM\nMot-clé ManyChat : VIDEOS\nPage de liens : https://exemple.test/v (dépôt x)\n\n## Caption (à coller)\n"
          "Comment VIDEOS now\n\n## DM\nTiens : https://exemple.test/v\n")
p = reels.lire_pack(poser("essai/un", SIMPLE))
verifier("l'autre format, sans bloc", (p.mot_cle, p.page, p.caption, p.dm),
         ("VIDEOS", "https://exemple.test/v", "Comment VIDEOS now", "Tiens : https://exemple.test/v"))
p = reels.lire_pack(poser("essai/un", "# Reel\n## Caption\nComment FREE now\n## DM ManyChat (mot-clé FREE)\nhttps://exemple.test/f\n"))
verifier("le mot-clé dans un titre, la page dans le DM", (p.mot_cle, p.page), ("FREE", "https://exemple.test/f"))
p = reels.lire_pack(poser("essai/un", SIMPLE.replace(": VIDEOS", ": à donner par Steve")))
verifier("« à donner par Steve » n'est pas un mot-clé", (p.mot_cle, "pas de mot-clé ManyChat" in reels.defauts(p)), ("", True))
verifier("un .md sans caption n'est pas un pack", reels.lire_pack(poser("essai/un", "# Notes\nMot-clé ManyChat : ALPHA\n")), None)
verifier("un fichier énorme non plus", reels.lire_pack(poser("essai/un", SIMPLE + "x" * reels.TAILLE_MAX)), None)
(TMP / "essai/un.md").unlink()

print("— Les défauts, un par un (le même bon pack, abîmé une fois)")
BASE = BON.format(n=1, titre="T", mot="ALPHA", page="alpha")
for nom, avant, apres, attendu in (
    ("un sixième hashtag", "#cinq", "#cinq #six", "6 hashtags (au plus 5)"),
    ("mot-clé d'un ancien reel dans la caption", "Comment ALPHA and", "Comment ALPHA or Comment OLD and",
     "la caption : demande de commenter OLD au lieu de ALPHA"),
    ("… à l'écran", "“ALPHA”", "“OLD”", "les textes à l'écran : demande de commenter OLD au lieu de ALPHA"),
    ("guillemets dans la caption", "Comment ALPHA and", "Comment \"ALPHA\" and", "mot-clé entre guillemets dans la caption"),
    ("première ligne sans l'appel", "Comment ALPHA and", "Hello!\nComment ALPHA and",
     "la première ligne de la caption ne dit pas « Comment ALPHA »"),
    ("le DM vers une autre page", "go: https://exemple.test/alpha", "go: https://exemple.test/beta",
     "le DM n'envoie pas vers la page du pack"),
    ("pas de DM", "## Message ManyChat", "## Autre chose", "pas de DM ManyChat"),
    ("caption trop longue", "café time", "café " + "x" * 2200, None),
):
    trouves = defauts(BASE.replace(avant, apres))
    if attendu is None:
        verifier(nom, (len(trouves), "Instagram en prend 2200" in trouves[0]), (1, True))
    else:
        verifier(nom, trouves, [attendu])
verifier("un lien avec une ancre (#) n'est pas un hashtag", defauts(BASE.replace("café", "https://exemple.test/a/#six")), [])

print("— Entre deux packs")
poser("lot1/reel02", n=2, titre="Two brains", mot="BETA", page="beta")
poser("lot2/reel01", n=1, titre="One world", mot="GAMMA", page="gamma", quand=5000)
poser("lot2/reel02", n=2, titre="Big data", mot="DELTA", page="delta", quand=5000)
t, erreur = appeler(reels.verifier_reels)
verifier("le dernier lot, tout bon", ("lot2 : 2 pack(s) relus, 2 sans défaut." in t, "Entre deux reels" in t, erreur), (True, False, False))
verifier("il dit ce qu'il n'a pas vérifié", "que les pages s'ouvrent" in t, True)
poser("lot2/reel02", n=2, titre="Big data", mot="ALPHA", page="delta", quand=5000)
t, _ = appeler(reels.verifier_reels)
verifier("un mot-clé déjà pris par un ANCIEN lot, pour une autre page",
         "ALPHA mène à des pages différentes : lot1/reel01 (https://exemple.test/alpha/), lot2/reel02" in t, True)
poser("lot2/reel02", n=2, titre="Big data", mot="ALPHA", page="alpha", quand=5000)
verifier("le même mot-clé pour la même page : rien à dire", "mène à" in appeler(reels.verifier_reels)[0], False)
poser("lot2/reel02", n=9, titre="THREE robots!", mot="DELTA", page="delta", quand=5000)
verifier("le même titre deux fois (numéro, casse, ponctuation ignorés)",
         "même titre : lot1/reel01, lot2/reel02" in appeler(reels.verifier_reels)[0], True)
poser("lot2/reel02", n=2, titre="Big data", mot="DELTA", page="delta", quand=5000)
poser("lot2/save/reel02", n=2, titre="Big data", mot="DELTA", page="ancienne", quand=9000)
verifier("save/ (l'ancienne version) est ignoré", len(reels.packs()), 4)

print("— Trouver le bon")
for quoi, lot, attendu in (("2", "", "lot2/reel02"), ("reel 02", "", "lot2/reel02"), ("le 2", "lot 1", "lot1/reel02"), ("2", "1", "lot1/reel02"),
                           ("beta", "", "lot1/reel02"), ("two brains", "", "lot1/reel02"), ("lot1/reel01", "", "lot1/reel01")):
    r = reels.trouver(quoi, lot)
    verifier(f"« {quoi} » {lot}", getattr(r, "id", r), attendu)
verifier("inconnu : refusé", reels.trouver("77"), "Refusé : aucun reel ne correspond dans lot2.")
verifier("vide : refusé", str(reels.trouver("")).startswith("Refusé"), True)
verifier("lot inconnu : refusé", str(reels.trouver("1", "lot9")).startswith("Refusé"), True)
poser("lot1/reel03", n=3, titre="Two hands", mot="BETA", page="beta")
r = reels.trouver("BETA")
verifier("plusieurs : il ne choisit pas, il les nomme", ("plusieurs" in r, "lot1/reel02, lot1/reel03" in r), (True, True))
(TMP / "lot1/reel03.md").unlink()

print("— Le suivi")
verifier("noté monté", appeler(reels.noter_reel, reel="2", etat="monté"), ("Noté : lot2/reel02, monté.", False))
t, _ = appeler(reels.mes_reels)
verifier("le compte, et le monté passe devant", ("1 prêt(s), 1 monté(s), 0 posté(s)" in t, "Le prochain à poster : lot2/reel02" in t), (True, True))
verifier("« poste » sans accent", appeler(reels.noter_reel, reel="2", etat="poste")[0], "Noté : lot2/reel02, posté.")
verifier("ses vues, sans redire l'état", appeler(reels.noter_reel, reel="DELTA", vues=12000)[0], "Noté : lot2/reel02, posté, 12000 vues.")
tout = reels.suivi()
reels._ecrire({**tout, "lot2/reel02": tout["lot2/reel02"] | {"poste_le": "2020-01-01"}})
appeler(reels.noter_reel, reel="2", commentaires=40)
f = reels.suivi()["lot2/reel02"]
verifier("d'autres chiffres gardent les vues et le jour où il est sorti", (f["vues"], f["commentaires"], f["poste_le"]), (12000, 40, "2020-01-01"))
t, _ = appeler(reels.mes_reels)
verifier("les mieux vus ; sorti il y a longtemps, il ne compte pas cette semaine",
         ("« Reel 02 : Big data » 12 000 vues" in t, "7 derniers jours" in t, "Le prochain à monter : lot2/reel01" in t), (True, False, True))
appeler(reels.noter_reel, reel="1", etat="posté")
verifier("posté aujourd'hui : il compte", "Postés ces 7 derniers jours, tous lots : 1." in appeler(reels.mes_reels)[0], True)
verifier("seulement un état", "reel" in appeler(reels.mes_reels, lot="lot1", etat="posté")[0].partition("\n- ")[2], False)
for nom, args in (("état inventé", {"etat": "brouillon"}), ("ni état ni chiffre", {}), ("vues négatives", {"vues": -1}), ("vues en texte", {"vues": "12k"}),
                  ("un booléen", {"vues": True}), ("des vues sur un reel pas posté", {"etat": "monté", "vues": 5})):
    verifier(f"refusé : {nom}", appeler(reels.noter_reel, reel="1", **args)[1], True)
reels.FICHIER.write_text("{abîmé", encoding="utf-8")
verifier("suivi illisible : refusé, et pas écrasé", (appeler(reels.noter_reel, reel="1", etat="monté")[1], appeler(reels.mes_reels)[1],
         reels.FICHIER.read_text(encoding="utf-8")), (True, True, "{abîmé"))
reels.FICHIER.unlink()

print("— Copier")
t, erreur = appeler(reels.copier_reel, reel="2")
verifier("la caption, mot pour mot (accents, emoji)", (colles[-1] == reels.trouver("2").caption, "café time 🚀" in colles[-1], erreur), (True, True, False))
verifier("la réponse ne cite pas le pack", (t.startswith("Copié : caption de lot2/reel02 ("), "café" in t), (True, False))
for quoi, attendu in (("dm", "Here you go: https://exemple.test/delta"), ("mot-clé", "DELTA"), ("page", "https://exemple.test/delta/")):
    appeler(reels.copier_reel, reel="2", quoi=quoi)
    verifier(f"copier : {quoi}", colles[-1], attendu)
poser("lot2/reel02", BASE.replace("#cinq", "#cinq #six"), quand=5000)
verifier("un pack fautif : copié, mais il prévient", "1 défaut(s)" in appeler(reels.copier_reel, reel="2")[0], True)
n = len(colles)
verifier("quoi inventé : refusé, rien de copié", (appeler(reels.copier_reel, reel="2", quoi="tout")[1], len(colles)), (True, n))
eveil.ENTREE = lambda commande, texte: False
verifier("presse-papiers en panne : il le dit", appeler(reels.copier_reel, reel="2")[1], True)

print("— Branchés, à leur place")
noms = {t.name for t in outils.OUTILS}
verifier("les quatre outils sont chez Steve", {t.name for t in reels.OUTILS_REELS} <= noms, True)
verifier("permis sans question", {politique(J + t.name, {}) for t in reels.OUTILS_REELS}, {Decision.OUI})
verifier("ce qui cite un pack est un texte venu d'ailleurs, pas « noté » ni « copié »",
         [lit_dehors(J + n) for n in ("verifier_reels", "mes_reels", "noter_reel", "copier_reel")], [True, True, False, False])
verifier("noter et copier ne passent pas pour des lectures", [est_lecture(J + n) for n in ("noter_reel", "copier_reel")], [False, False])
verifier("un agent de fond ne touche pas à ton presse-papiers", "copier_reel" in fond.COLLE_PAR_STEVE, True)
verifier("le suivi est sauvegardé", "espace/reels.json" in sauvegarde.FICHIERS, True)
c = brain._consignes(False)
verifier("les consignes les citent", all(t.name in c for t in reels.OUTILS_REELS), True)

print(f"{total - len(echecs)}/{total} vérifications passent", flush=True)
os._exit(1 if echecs else 0)
