"""Le crochet qui refuse les attentes seules sur Chrome, pour que Steve ne perde pas un tour à dormir.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_accelerer.py
"""

import asyncio
import os
import threading

threading.Timer(30, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import accelerer  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


def geste(action: str, **plus) -> dict:
    return {"tool_name": accelerer.CHROME_COMPUTER, "tool_input": {"action": action, **plus}}


def decision(sortie: dict):
    return sortie.get("hookSpecificOutput", {}).get("permissionDecision")


async def main() -> None:
    a = accelerer.Accelerateur()
    verifier("une attente courte est refusée", decision(await a.avant(geste("wait", duration=3))), "deny")
    a = accelerer.Accelerateur()
    s = await a.avant(geste("wait", duration=2))
    verifier("la raison dit quoi faire à la place", "get_page_text" in s["hookSpecificOutput"]["permissionDecisionReason"], True)
    verifier("le crochet ne dit jamais « oui » à la place du gardien", "allow" not in str(s), True)
    verifier("s'il insiste, l'attente passe", await a.avant(geste("wait", duration=2)), {})
    verifier("puis elle est de nouveau suspecte après un autre geste", (await a.avant(geste("left_click")), decision(await a.avant(geste("wait", duration=1)))), ({}, "deny"))
    verifier("le compteur compte les refus (deux attentes refusées)", a.refuses, 2)

    b = accelerer.Accelerateur()
    verifier("une attente longue passe (page lente connue)", await b.avant(geste("wait", duration=10)), {})
    verifier(f"la limite : {accelerer.COURTE_S} s encore refusé", decision(await b.avant(geste("wait", duration=accelerer.COURTE_S))), "deny")
    verifier("juste au-dessus : passe", await accelerer.Accelerateur().avant(geste("wait", duration=accelerer.COURTE_S + 0.5)), {})
    verifier("une capture n'est pas touchée", await b.avant(geste("screenshot", scale=0.5)), {})
    verifier("un clic n'est pas touché", await b.avant(geste("left_click", coordinate=[1, 2])), {})
    verifier("un autre outil n'est pas touché", await b.avant({"tool_name": "mcp__claude-in-chrome__find", "tool_input": {}}), {})
    verifier("une durée absente ou illisible est refusée comme une attente courte",
             (decision(await accelerer.Accelerateur().avant(geste("wait"))),
              decision(await accelerer.Accelerateur().avant(geste("wait", duration="abc")))), ("deny", "deny"))
    verifier("une entrée sans outil ne plante pas", await b.avant({}), {})
    verifier("une entrée mal formée ne plante pas", await b.avant({"tool_name": accelerer.CHROME_COMPUTER, "tool_input": None}), {})


asyncio.run(main())
print(f"\n{'✅' if not echecs else '❌'} accélérer : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
