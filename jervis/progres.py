"""Il refait le même geste et rien ne change : on le lui dit, au lieu de le laisser tourner en rond.

Un agent laissé libre a un défaut connu : le bouton ne répond pas, alors il reclique, relit la même page, reclique…
et brûle ton abonnement sans avancer. Ici, chaque outil fini est comparé aux derniers : même outil, mêmes réglages,
même résultat au mot près, c'est un tour pour rien. Au troisième, il le lit à la suite du résultat et change de
méthode ; au cinquième, il lui est demandé de s'arrêter là et de le dire. (Idée de Freefall, licence MIT : un geste
ne compte que si quelque chose a changé ; le code est écrit pour Steve.)

- Rien n'est bloqué : c'est une remarque, il garde la main (attendre un long calcul en le relisant reste permis).
- Un geste neuf entre-temps (un fichier modifié, une page qui défile, une barre qui avance) remet le compte à zéro :
  relancer les tests après chaque correction, c'est avancer, même s'ils répondent pareil.
- Seule une empreinte est gardée, en mémoire : ni ce qu'il a tapé, ni ce qu'il a lu.

Test : PYTHONPATH=. .venv/bin/python tests/test_progres.py
"""

from __future__ import annotations

import hashlib
import json
from collections import deque

FENETRE = 12     # les derniers outils comparés : attrape aussi « clic, capture, clic, capture… »
ALERTE = 3       # le même tour pour rien, trois fois : change de méthode
ARRET = 5        # cinq fois : il s'arrête là et te le dit

CHANGE = ("[Steve, contrôle automatique] {n} fois le même appel avec exactement le même résultat : ça n'avance pas. "
          "Ne le refais pas à l'identique. Regarde où tu en es, puis essaie un autre chemin (un autre outil, un autre "
          "élément, une autre page). Si tu attends quelque chose, espace tes vérifications.")
ARRETE = ("[Steve, contrôle automatique] {n} fois le même appel avec exactement le même résultat. Cette voie est "
          "bouchée : abandonne-la. S'il n'y en a pas d'autre, arrête-toi et dis simplement ce qui bloque et ce qui "
          "est déjà fait, sans prétendre avoir réussi.")


class Progres:
    """Un par conversation (Steve) ou par tâche (un agent)."""

    def __init__(self) -> None:
        self._derniers: deque[bytes] = deque(maxlen=FENETRE)

    def oublier(self) -> None:
        """Une nouvelle demande : « descends » dit trois fois n'est pas tourner en rond."""
        self._derniers.clear()

    def noter(self, entree: dict) -> str:
        """Un outil vient de finir (ou de rater) : ce qu'il faut dire à Claude, ou « » (presque toujours)."""
        rendu = entree.get("error") if "error" in entree else entree.get("tool_response")
        try:
            tout = json.dumps([entree.get("tool_name"), entree.get("tool_input"), rendu], sort_keys=True, default=str)
        except (TypeError, ValueError):
            return ""   # illisible : on ne peut pas comparer, on ne dit rien
        empreinte = hashlib.sha256(tout.encode("utf-8", "replace")).digest()
        self._derniers.append(empreinte)
        n = 0
        for vue in reversed(self._derniers):   # en remontant, jusqu'au dernier geste fait une seule fois : lui avançait
            if self._derniers.count(vue) == 1:
                break
            n += vue == empreinte
        return (ARRETE if n >= ARRET else CHANGE).format(n=n) if n >= ALERTE else ""
