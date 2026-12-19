"""Obsidian et la mémoire : le coffre reçoit les fichiers sans rien écraser, et la mémoire ne se vide plus par
accident (copie avant chaque grosse perte, « remplace » trop large refusé).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_obsidian.py

Tout se passe dans un dossier temporaire : ni memoire.md ni sauvegardes/ réels ne sont touchés.
"""

import os
import tempfile
import threading
from pathlib import Path

threading.Timer(60, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import obsidian, outils, sauvegarde, config  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


tmp = Path(tempfile.mkdtemp(prefix="test-obsidian-"))

# ── preparer ──
src, coffre_, cote = tmp / "jervis", tmp / "vault" / "Steve", tmp / "sauv"
src.mkdir()
(src / "memoire.md").write_text("## Toi\n- Il s'appelle Koka.\n", encoding="utf-8")
(src / "lecons.md").write_text("- une leçon\n", encoding="utf-8")
faits = obsidian.preparer(src, coffre_, cote)
verifier("copie la mémoire", (coffre_ / "memoire.md").read_text(encoding="utf-8"), "## Toi\n- Il s'appelle Koka.\n")
verifier("copie les leçons", (coffre_ / "lecons.md").exists(), True)
verifier("pas de fichier fantôme (lexique absent)", (coffre_ / "lexique.md").exists(), False)
verifier("note d'accueil", "[[memoire]]" in (coffre_ / "Steve.md").read_text(encoding="utf-8"), True)
verifier("l'original reste", (src / "memoire.md").exists(), True)
verifier("dit ce qu'il a fait", any("memoire.md copié" in f for f in faits), True)

# Il a corrigé la mémoire dans Obsidian : on n'écrase JAMAIS
(coffre_ / "memoire.md").write_text("## Toi\n- Il s'appelle Konstantine (corrigé dans Obsidian).\n", encoding="utf-8")
faits = obsidian.preparer(src, coffre_, cote)
verifier("le coffre garde sa version", "corrigé dans Obsidian" in (coffre_ / "memoire.md").read_text(encoding="utf-8"), True)
verifier("l'ancienne est mise de côté", len(list((cote / "avant-obsidian").glob("*-memoire.md"))), 1)
obsidian.preparer(src, coffre_, cote)
verifier("pas une copie de plus à chaque démarrage", len(list((cote / "avant-obsidian").glob("*-memoire.md"))), 1)
verifier("rien d'autre à dire la 2e fois", obsidian.preparer(src, coffre_, cote), [])
verifier("Obsidian non branché : rien", obsidian.preparer(src, src, cote), [])
(tmp / "fichier").write_text("x")
verifier("une erreur est une phrase, pas une exception",
         obsidian.preparer(src, tmp / "fichier" / "Steve", cote)[0].startswith("Obsidian n'a pas pu être préparé"), True)

# ── la config suit le coffre ──
verifier("sans réglage : dans ~/Jervis", config.DOSSIER_MEMOIRE == config.DOSSIER or bool(config.OBSIDIAN), True)

# ── la mémoire elle-même ──
outils.MEMOIRE = tmp / "memoire-test.md"
outils.DOSSIER_COPIES = tmp / "copies"
outils.MEMOIRE.write_text("", encoding="utf-8")
for i in range(8):
    outils.memoriser(f"Fait numéro {i} sur sa vie", "Toi")
verifier("8 faits retenus", outils.MEMOIRE.read_text(encoding="utf-8").count("\n- "), 8)
verifier("une copie du jour", len(list((tmp / "copies").glob("memoire-*.md"))) >= 1, True)

# « remplace » avec un mot trop courant : refusé, rien ne bouge
avant = outils.MEMOIRE.read_text(encoding="utf-8")
dit = outils.memoriser("Il a un nouveau fait", "Toi", remplace="fait")
verifier("remplace trop large : refusé", dit.startswith("Pas retenu"), True)
verifier("…et la mémoire n'a pas bougé", outils.MEMOIRE.read_text(encoding="utf-8"), avant)
dit = outils.memoriser("Il aime le numéro neuf", "Toi", remplace="numéro 3")
verifier("remplace précis : ok", "1 ancienne" in dit, True)
verifier("…l'ancien va dans « Ce qui n'est plus vrai »", "Fait numéro 3 sur sa vie  (jusqu'au" in outils.MEMOIRE.read_text(encoding="utf-8"), True)

# Une grosse perte (oublier beaucoup d'un coup) : une copie « avant-perte » est faite d'abord
import asyncio  # noqa: E402
asyncio.run(outils.oublier.handler({"texte": "sur sa vie"}))
verifier("copie avant la grosse perte", len(list((tmp / "copies").glob("*avant-perte*"))), 1)
perdue = next((tmp / "copies").glob("*avant-perte*")).read_text(encoding="utf-8")
verifier("…et elle contient encore les faits", "Fait numéro 5 sur sa vie" in perdue, True)

# ── la sauvegarde suit le coffre ──
src2 = tmp / "dossier"
src2.mkdir()
(src2 / "reglages.json").write_text("{}")
verifier("sauvegarde : un dossier à part reste lui-même", [c for _, c in sauvegarde.a_sauver(src2, tmp / "pas-d-agent")], ["reglages.json"])

print(f"\n{'✅' if not echecs else '❌'} obsidian : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
