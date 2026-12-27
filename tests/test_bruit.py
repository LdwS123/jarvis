"""Le bruit ne lui fait plus dépenser un tour : transcriptions en boucle, miettes attrapées pendant qu'il répond,
phrases qui ne sont pas pour lui. Et surtout : tes vraies phrases courtes passent toujours.

Lancer : .venv/bin/python tests/test_bruit.py
"""

import builtins
import dis
import os
import sys
import threading
from pathlib import Path

threading.Timer(150, lambda: (print("❌ test bloqué", flush=True), os._exit(2))).start()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jervis import __main__ as m  # noqa: E402
from jervis import config, naturel  # noqa: E402
from jervis.brain import MARQUE_PAS_LU  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    bon = obtenu == attendu
    print(f"{'✅' if bon else '❌'} {nom}" + ("" if bon else f"\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}"))
    if not bon:
        echecs.append(nom)


print("🔁 Transcriptions en boucle")
for entendu, attendu in {
    "Non, non, non, non, non, non, non, rendez-vous.": "Non, rendez-vous.",
    "C'est très très très très très très fort": "C'est très fort",
    "Steve, stop stop stop stop stop": "Steve, stop",
    "Oui oui oui oui": "Oui",
    "Stop, stop, stop, stop, stop, stop, stop, stop, stop.": "Stop.",
    "C'est ça, " * 20 + "c'est ça.": "",
    "No no no no no.": "",
    "test test test test test test test test": "",
    "la la la la la": "",
    # On n'y touche pas : rien ne tourne en boucle, ou la répétition compte
    "non non non": "non non non",
    "C'est très très bien": "C'est très très bien",
    "le code c'est zéro zéro zéro zéro": "le code c'est zéro zéro zéro zéro",
    "0 0 0 0 0": "0 0 0 0 0",
    "nous nous sommes vus, et nous nous reverrons": "nous nous sommes vus, et nous nous reverrons",
    "Mets de la musique": "Mets de la musique",
}.items():
    verifier(f"« {entendu[:45]} »", naturel.sans_begaiement(entendu), attendu)
verifier("son nom répété l'appelle toujours", bool(m.NOM.search(naturel.corriger_transcription(
    " ".join([config.PRENOM] * 8)))), True)
verifier("branché sur ce que le micro entend", naturel.corriger_transcription("No no no no no."), "")

print("\n🧹 Miettes pendant sa réponse")
DEMANDE = "Est-ce que tu peux me trouver une musique pour la vidéo ?"
for ajout in ("Je crois.", "Mais en gros", "les trucs.", "C'est parfait.", "I'm cool on that.", "What's up, but"):
    verifier(f"« {ajout} » : laissé de côté", m.miette(ajout, DEMANDE), True)
    verifier("… même dit par-dessus sa fin de réponse", m.miette(MARQUE_PAS_LU + ajout, DEMANDE), True)
for ajout in ("Et il faut remettre aussi la musique.", "Tu peux remettre la musique.", "Donc à quatorze.", "Sur Cra",
              "en bleu", "Ouvre Spotify", "Hold on, yes.", "Quoi ?", "Non", "Non, je crois", "Just Eat",
              "stop the music", "Skip this one", "please open that", f"{config.PRENOM} what is that", "musique classique",
              "version courte", "Bur carbure.", "Je crois qu'il faut changer la couleur", ""):
    verifier(f"« {ajout} » : il l'écoute", m.miette(ajout, DEMANDE), False)
verifier("il venait de poser une question : tout compte", m.miette("Je crois.", DEMANDE, question=True), False)
verifier("tu lui parles anglais : ce n'est pas une bribe",
         m.miette("I'm cool on that.", "what is the weather in Paris for this week"), False)
verifier("« c'est bon, merci » reste un au revoir", m.miette("C'est bon, merci", DEMANDE), False)

print("\n🤫 Trois phrases qui n'étaient pas pour lui")
p = m.PasPourLui()
for _ in range(2):
    p.noter("", "Il fait beau.", "Il fait beau.")
verifier("deux : il écoute encore", p.trop(), False)
p.noter("", "Il fait beau.", "Il fait beau.")
verifier("trois : il repasse en veille", p.trop(), True)
p.noter("Voilà.", "Il fait beau.", "Voilà.")
verifier("une vraie réponse remet à zéro", (p.trop(), p.suite), (False, 0))
p.suite = 2
p.noter("", "Il fait beau.", "")
verifier("une action faite sans un mot ne compte pas", p.suite, 0)
p.suite = 2
p.noter(" (interrompu)", "Il fait beau.", "Il fait beau.")
verifier("une coupure non plus", p.suite, 0)

# La boucle vocale ne tourne pas dans les tests (il lui faut le micro) : au moins, chaque nom qu'elle lit existe.
def noms_inconnus(code) -> set[str]:
    trouves = {i.argval for i in dis.get_instructions(code) if i.opname == "LOAD_GLOBAL"}
    trouves = {n for n in trouves if not hasattr(m, n) and not hasattr(builtins, n)}
    return trouves.union(*(noms_inconnus(c) for c in code.co_consts if hasattr(c, "co_code")))


verifier("la boucle vocale ne lit aucun nom qui n'existe pas", noms_inconnus(m.mode_vocal.__code__), set())

print(f"\n{'✅' if not echecs else '❌'} {total - len(echecs)}/{total} vérifications OK")
sys.stdout.flush()
os._exit(0 if not echecs else 1)
