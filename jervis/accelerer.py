"""Moins d'allers-retours avec Claude quand il pilote ton Chrome.

Dans jervis.log, un « attends 3 secondes » seul revenait 886 fois : chacun est un tour complet avec Claude (il
relit tout son contexte, environ 278 000 jetons) pour ne rien faire d'autre que dormir, puis une capture ou une
lecture qu'il aurait pu faire tout de suite. Les consignes ne suffisent pas, il y revient : c'est donc un crochet
de code (PreToolUse) qui refuse la première attente courte et dit quoi faire à la place. Il ne dit jamais « oui »
à la place du gardien : il refuse ou il laisse passer, rien d'autre.
"""

from __future__ import annotations

CHROME_COMPUTER = "mcp__claude-in-chrome__computer"
COURTE_S = 4   # au-delà, il sait que la page est lente (connexion, envoi, export) : on le laisse attendre

REFUS = ("Pas d'attente seule : chaque « wait » coûte un tour entier pour rien. Lis la page tout de suite (find, "
         "get_page_text ou read_page attendent que la page soit prête), ou si tu dois vraiment attendre, mets le "
         "wait dans un browser_batch avec la lecture qui suit. Si la page n'est pas prête, redemande le wait : "
         "je le laisse passer cette fois.")


class Accelerateur:
    """Un par session. Refuse une attente courte, une seule fois de suite ; une insistance passe."""

    def __init__(self) -> None:
        self.refuses = 0          # combien d'attentes refusées depuis le début (pour le tableau de bord, plus tard)
        self._vient_de_refuser = False

    async def avant(self, entree: dict, _id: str | None = None, _contexte=None) -> dict:
        """(Crochet PreToolUse, sur l'outil `computer` de Chrome) {} laisse passer ; sinon un refus avec sa raison."""
        if entree.get("tool_name") != CHROME_COMPUTER:
            return {}
        geste = entree.get("tool_input") if isinstance(entree.get("tool_input"), dict) else {}
        if geste.get("action") != "wait":
            self._vient_de_refuser = False   # il a fait autre chose : la prochaine attente est de nouveau suspecte
            return {}
        try:
            duree = float(geste.get("duration") or 0)
        except (TypeError, ValueError):
            duree = 0.0
        if duree > COURTE_S or self._vient_de_refuser:
            self._vient_de_refuser = False
            return {}
        self._vient_de_refuser = True
        self.refuses += 1
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": REFUS}}
