"""Test : le même geste au même résultat est signalé, un vrai progrès jamais.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_progres.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jervis import brain, fond, progres  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


def outil(nom: str, entree=None, rendu="ok") -> dict:
    return {"tool_name": nom, "tool_input": entree or {}, "tool_response": rendu}


def suite(*gestes: dict) -> list[bool]:
    p = progres.Progres()
    return [bool(p.noter(g)) for g in gestes]


CLIC, PAGE = outil("click", {"on": "B1"}), outil("snapshot", rendu="la même page")
verifier("trois fois le même appel : signalé au 3e", suite(CLIC, CLIC, CLIC), [False, False, True])
verifier("clic, page, clic, page… : signalé aussi", suite(CLIC, PAGE, CLIC, PAGE, CLIC, PAGE),
         [False, False, False, False, True, True])
verifier("le résultat change : il avance", suite(*(outil("scroll", rendu=f"ligne {i}") for i in range(6))), [False] * 6)
verifier("corriger puis relancer les tests, même réponse : il avance",
         suite(*(g for i in range(5) for g in (outil("Edit", {"n": i}), outil("Bash", {"command": "pytest"})))), [False] * 10)
verifier("un geste neuf remet à zéro", suite(CLIC, CLIC, outil("Read"), CLIC, CLIC, CLIC),
         [False, False, False, False, False, True])
rate = {"tool_name": "Bash", "tool_input": {"command": "x"}, "error": "introuvable"}
verifier("la même erreur trois fois : signalée", suite(rate, rate, rate), [False, False, True])

p = progres.Progres()
dits = [p.noter(CLIC) for _ in range(5)]
verifier("3e : change de méthode ; 5e : arrête cette voie", ("autre chemin" in dits[2], "bouchée" in dits[4]), (True, True))
p.oublier()
verifier("nouvelle demande : le compte repart", p.noter(CLIC), "")
verifier("rien de lu n'est gardé, qu'une empreinte", all(isinstance(e, bytes) and len(e) == 32 for e in p._derniers), True)


async def branche() -> None:
    async def parler(_): pass
    async def confirmer(_): return True
    c = brain.Cerveau(parler, confirmer, journal=lambda *_: None, anticiper=None, patience=False)
    for _ in range(2):
        verifier("Steve : rien les deux premières fois", await c._apres_outil(CLIC, None, None), {})
    sortie = (await c._apres_outil(CLIC, None, None))["hookSpecificOutput"]
    verifier("Steve : il le lit à la suite du 3e résultat", "3 fois le même appel" in sortie["additionalContext"], True)
    for _ in range(4):
        r = await c._apres_outil({**PAGE, "agent_id": "a1"}, None, None)
    verifier("Steve : ses sous-agents ne comptent pas", r, {})
    for _ in range(3):
        r = await c._outil_rate(rate, None, None)
    verifier("Steve : la même erreur aussi", r["hookSpecificOutput"]["hookEventName"], "PostToolUseFailure")

    t = fond.Taches(fond.Standard(), lambda *_: None)
    tache = fond.Tache(1, "essai", "essai")
    crochet = t._options(tache).hooks["PostToolUse"][0].hooks[0]
    for _ in range(2):
        verifier("agent : rien les deux premières fois", await crochet(CLIC, None, None), {})
    verifier("agent : il le lit au 3e", "3 fois le même appel" in
             (await crochet(CLIC, None, None))["hookSpecificOutput"]["additionalContext"], True)


asyncio.run(branche())
print(f"{'✅' if not echecs else '❌'} progrès : {total - len(echecs)}/{total} vérifications OK")
sys.exit(1 if echecs else 0)
