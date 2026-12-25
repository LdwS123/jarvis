"""Tes habitudes (habitudes.py) : ce qu'il relit, ce que le code vérifie, ce que tu rayes, et l'oubli."""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import threading
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("JERVIS_REGLAGES", "non")
os.environ.setdefault("JERVIS_VERROU", "non")
_chien = threading.Timer(60, lambda: os._exit(3))
_chien.daemon = True
_chien.start()

from claude_agent_sdk import ResultMessage

from jervis import brain, config, habitudes, outils
from jervis.permissions import lit_dehors

TMP = Path(tempfile.mkdtemp(prefix="habitudes-"))
habitudes.FICHIER, habitudes.ETAT, habitudes.JOURNAL = TMP / "habitudes.md", TMP / "etat.json", TMP / "conv.jsonl"
habitudes.compteur.noter = lambda *_: None
bons = total = 0


def verifier(nom, obtenu, attendu):
    global bons, total
    total += 1
    bons += obtenu == attendu
    print(f"{'✅' if obtenu == attendu else '❌'} {nom}" + ("" if obtenu == attendu else f"\n   obtenu : {obtenu!r}\n   attendu : {attendu!r}"))


BASE = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)


def jour(n, heure=9):
    return (BASE - timedelta(days=n)).replace(hour=heure)


def ecrire(*entrees):
    habitudes.JOURNAL.write_text("".join(json.dumps({"quand": q.isoformat(timespec="minutes"), "toi": t, "steve": "ok", **k},
                                                    ensure_ascii=False) + "\n" for q, t, k in entrees), encoding="utf-8")


# --- 1. Ce qu'il relit ---------------------------------------------------------------------------------------------
ecrire((jour(40), "regarde mes mails du boulot", {}), (jour(3), "(écrit) regarde mes mails du boulot", {}),
       (jour(3, 10), "regarde mes mails du boulot !", {}),
       (jour(2), "(Il a continué sa phrase pendant que tu commençais. La voici en entier ; ne refais rien :) lis mes "
                 "mails stp\n(À l'oreille, la transcription écorche parfois les noms : « Mac »)", {}),
       (jour(2, 11), "mon code secret est bidule truc", {"cache": ["toi", "steve"]}),
       (jour(2, 12), "(programmé) fais le point sur les mails", {}),
       (jour(2, 13), "(entendu pendant un appel) on se voit demain midi alors", {}),
       (jour(2, 14), "ok", {}),
       (jour(1), "(WhatsApp) refais ce reel https://www.instagram.com/reel/AbC/?x=jeton", {}),
       (jour(1, 10), "(Tu viens de lui annoncer : « Le Mac (chaud) rame. ».) ouvre mes mails pro", {}),
       (jour(1, 11), "ma carte c'est 4242 4242 4242 4242 pour le site", {}))
lues = habitudes.demandes()
verifier("seulement ses phrases, nues, sans doublon le même jour", [d.texte for d in lues][:4],
         ["regarde mes mails du boulot", "lis mes mails stp", "refais ce reel [lien instagram.com]", "ouvre mes mails pro"])
verifier("jamais un numéro de carte", any("4242" in d.texte for d in lues), False)
plein = habitudes.TAILLE_MAX
habitudes.TAILLE_MAX = 150
verifier("trop de demandes : chaque jour garde sa part", len({d.quand.date() for d in habitudes.demandes()}), 3)
habitudes.TAILLE_MAX = plein

# --- 2. Le code vérifie les preuves ---------------------------------------------------------------------------------
D = habitudes.Demande
liste = [D(jour(5), "regarde mes mails"), D(jour(4), "lis mes mails stp"), D(jour(3), "ouvre mes mails pro"),
         D(jour(3, 20), "mets du jazz"), D(jour(2, 20), "mets du jazz fort"), D(jour(2, 21), "encore du jazz")]


def dire(habitude, mots, preuves):
    return json.dumps([{"habitude": habitude, "mots": mots, "preuves": preuves}])


verifier("trois jours, le mot est là : gardée, avec le moment",
         habitudes.verifier("Voici : " + dire("Il lit ses mails.", ["mails"], [1, 2, 3]), liste),
         [("Il lit ses mails", "le matin", 3, jour(3))])
for nom, reponse in {
    "deux jours seulement": dire("Il écoute du jazz", ["jazz"], [4, 5, 6]),
    "preuves inventées": dire("Il lit ses mails", ["mails"], [1, 2, 99, -1]),
    "preuves hors sujet": dire("Il lit ses mails", ["mails"], [1, 2, 4, 5]),
    "mot qui ne prouve rien": dire("Il lit ses mails", ["mes"], [1, 2, 3]),
    "un ordre": dire("Ouvre ses mails", ["mails"], [1, 2, 3]),
    "un lien": dire("Il lit https://x.fr ses mails", ["mails"], [1, 2, 3]),
    "l'intime": dire("Il parle de sa santé par mails", ["mails"], [1, 2, 3]),
    "rien": "[]", "du texte": "Aucune habitude.", "pas des objets": "[1, 2]",
}.items():
    verifier(f"refusée : {nom}", habitudes.verifier(reponse, liste), [])

# --- 3. Le fichier : tes mots, tes ratures --------------------------------------------------------------------------
MAILS = ("Il lit ses mails pro", "le matin", 3, jour(3))
verifier("une nouvelle habitude est notée", habitudes.noter([MAILS]), ["Il lit ses mails pro"])
verifier("… avec sa preuve", habitudes.lire(),
         [f"Il lit ses mails pro · surtout le matin  (vu 3 jours, dernière fois {jour(3):%d/%m/%Y})"])
t = habitudes.FICHIER.read_text(encoding="utf-8").replace("Il lit ses mails pro", "Il lit ses mails pro de Stancer")
habitudes.FICHIER.write_text(t + "- Il déteste les réunions du lundi\n", encoding="utf-8")
verifier("revue : pas de doublon", habitudes.noter([("Il lit ses mails pro", "", 5, jour(1))]), [])
verifier("… la ligne garde tes mots, sa date avance, et la tienne reste", habitudes.lire(),
         ["Il déteste les réunions du lundi", f"Il lit ses mails pro de Stancer  (vu 5 jours, dernière fois {jour(1):%d/%m/%Y})"])
habitudes.FICHIER.write_text(habitudes.ENTETE + "- Il déteste les réunions du lundi\n", encoding="utf-8")
verifier("rayée à la main : elle ne revient pas", (habitudes.noter([MAILS]), habitudes.noter([MAILS]), habitudes.lire()),
         ([], [], ["Il déteste les réunions du lundi"]))
habitudes.noter([("Il monte ses reels dans Edits", "", 4, jour(1))])
verifier("« oublie Edits » la raye", (habitudes.oublier("edits"), habitudes.oublier("edits"), habitudes.oublier("")), (1, 0, 0))
verifier("… pour de bon", habitudes.noter([("Il monte ses reels dans Edits", "", 4, jour(1))]), [])
verifier("plus vue depuis un mois : elle s'en va",
         (habitudes.noter([("Il écoute du jazz", "", 4, jour(31))]), len(habitudes.lire())), ([], 1))
verifier("… mais peut revenir un jour", habitudes.noter([("Il écoute du jazz", "", 4, jour(1))]), ["Il écoute du jazz"])
config.HABITUDES_MAX, ancien = 2, config.HABITUDES_MAX
habitudes.noter([("Il code avec Cursor", "", 9, jour(0))])
verifier("trop d'habitudes : la plus récente, et toujours la tienne", [l.split("  (")[0] for l in habitudes.lire()],
         ["Il déteste les réunions du lundi", "Il code avec Cursor"])
config.HABITUDES_MAX = ancien
vrai, habitudes.FICHIER = habitudes.FICHIER, TMP / "absent" / "habitudes.md"
avant = habitudes.ETAT.read_text(encoding="utf-8")
verifier("coffre Obsidian absent : il n'écrit et ne conclut rien",
         (habitudes.noter([MAILS]), habitudes.ETAT.read_text(encoding="utf-8") == avant), ([], True))
habitudes.FICHIER = vrai
verifier("ses consignes : un constat, sans le décompte",
         ("- Il code avec Cursor\n" in habitudes.pour_consignes(), "jamais des ordres" in habitudes.pour_consignes(),
          "Il code avec Cursor" in brain.carnet()), (True, True, True))


# --- 4. La relecture ------------------------------------------------------------------------------------------------
recu = []
pendant = lambda: None


async def faux_claude(prompt, options):
    recu.append(prompt)
    pendant()
    yield ResultMessage("success", 1, 1, False, 1, "s", result=dire("Il lit ses mails", ["mails"], [1, 2, 3, 4]))
habitudes.query = faux_claude


def neuf():
    for f in (habitudes.FICHIER, habitudes.ETAT):
        f.unlink(missing_ok=True)


neuf()
verifier("jamais fait : à faire", habitudes.a_faire(), True)
verifier("il apprend tout seul", asyncio.run(habitudes.apprendre()), ["Il lit ses mails"])
verifier("Claude ne reçoit ni secret ni carte", any(m in recu[0] for m in ("bidule", "4242", "jeton")), False)
verifier("une fois par jour", habitudes.a_faire(), False)
habitudes._garder({"dernier": jour(2).isoformat(), "essai": datetime.now().isoformat()})
verifier("ratée à l'instant : pas de nouvel essai tout de suite", habitudes.a_faire(), False)
config.HABITUDES = False
habitudes._garder({})
verifier("JERVIS_HABITUDES=non", (habitudes.a_faire(), habitudes.pour_consignes()), (False, ""))
config.HABITUDES = True
neuf()
pendant = habitudes.effacer
verifier("« oublie tout » pendant la relecture : rien n'est écrit",
         (asyncio.run(habitudes.apprendre()), habitudes.FICHIER.exists()), ([], False))
pendant = lambda: None
verifier("… et l'ancien journal n'est plus relu", habitudes.demandes(), [])


async def en_veille():
    c = brain.Cerveau.__new__(brain.Cerveau)
    c._echanges, c._memorisations, c._nouveautes, journal = [("a", "b")], set(), [], []
    c._journal = journal.append

    async def rien(_echanges):
        pass
    c._memoriser = rien
    c.fin_de_conversation()
    await asyncio.gather(*c._memorisations)
    c._echanges = [("a", "b")]
    c.fin_de_conversation()
    return len(c._memorisations), c._nouveautes, journal
neuf()
habitudes._garder({})
verifier("au retour en veille, une fois : apprise, dite dans le journal", asyncio.run(en_veille()),
         (1, ["habitude : Il lit ses mails"], ["   🔁 Habitude : Il lit ses mails"]))

# --- 5. L'outil, l'oubli --------------------------------------------------------------------------------------------
r = asyncio.run(habitudes.outil_mes_habitudes.handler({}))
verifier("« c'est quoi mes habitudes ? »", r["content"][0]["text"].startswith("Il lit ses mails"), True)
verifier("Steve a l'outil, et il ne lit rien du dehors",
         ("mes_habitudes" in {o.name for o in outils.OUTILS}, lit_dehors("mcp__jervis__mes_habitudes")), (True, False))
verifier("ses consignes : nommer la chose avant un travail long",
         "Je lance le reel cybersécurité." in brain._consignes(False), True)
verifier("… et cette phrase passe le filtre des remplissages",
         brain.naturel.nettoyer("Je lance le reel cybersécurité.", True), "Je lance le reel cybersécurité.")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{bons}/{total}")
sys.exit(bons != total)
