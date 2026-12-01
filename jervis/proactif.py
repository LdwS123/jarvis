"""Proactif : ce qui le bloque et qu'il peut régler lui-même, il le règle, et te le dit.

Ses propres réglages passent par changer_reglage, sur une liste fermée (sa vitesse de parole, sa vitesse de
réponse, le micro, les langues que tu lui parles, sa voix) : la même validation que la page Réglages, écrite dans
le même reglages.json. La vitesse de parole compte tout de suite ; le reste, au prochain lancement de Steve.

Ce qu'il ne touche jamais seul, même s'il est bloqué : ses garde-fous (confirmations, verrou, déverrouillage
depuis le téléphone, écran allumé, paiements), son nom (le mot d'éveil), son modèle Claude. Là, il te dit quoi
changer, et c'est toi qui le fais (page Réglages, ou à la main).
"""

from __future__ import annotations

import os
from typing import Any

from claude_agent_sdk import tool

from . import reglages, vitesse

# Ce qu'il peut changer seul : rien qui touche à ta sécurité, à ton argent, à son mot d'éveil ni à son modèle.
PERMIS = {"VITESSE": "sa vitesse de parole", "EFFORT": "sa vitesse de réponse", "MICRO": "le micro",
          "LANGUES": "les langues que tu lui parles", "VOIX_LOCALE": "sa voix sur le Mac",
          "VOIX_NEURONALE": "sa voix Microsoft"}
# Ceux qu'il refuse avec la raison (les autres, inconnus de la liste, sont refusés aussi, sans plus d'explication).
REFUSES = {
    "PRENOM": "c'est le mot qui le réveille : il le change lui-même dans la page Réglages",
    "LANGUE": "sa langue principale change toutes tes consignes : c'est lui qui la choisit",
    "MODELE": "son modèle Claude (et ce qu'il coûte) : c'est lui qui le choisit",
    "CONFIRMATIONS": "un garde-fou", "VERROU": "un garde-fou", "DEVERROUILLER": "un garde-fou",
    "REVERROUILLER": "un garde-fou", "RESTER_EVEILLE": "un garde-fou (le Mac resterait ouvert)",
    "PAIEMENTS": "l'argent", "FOND_COMPTES": "un garde-fou", "APPEL_LOIN": "un garde-fou",
}


def _texte(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}]}


def _erreur(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}], "is_error": True}


def nom_du_reglage(nom: Any) -> str:
    """« vitesse », « JERVIS_VITESSE », « Vitesse » → « VITESSE »."""
    return str(nom or "").strip().upper().removeprefix("JERVIS_").replace(" ", "_").replace("-", "_")


def changer(nom: str, valeur: Any) -> tuple[bool, str]:
    """Change un de ses réglages permis. Rend (réussi, la phrase pour Claude)."""
    if nom in REFUSES or nom not in PERMIS:
        raison = REFUSES.get(nom, "il n'est pas dans ceux que tu peux changer seul")
        return False, (f"Pas toi : {nom or '?'}, {raison}. Dis-lui ce qu'il faudrait changer et pourquoi, en une "
                       f"phrase. Ceux que tu peux changer : {', '.join(sorted(PERMIS))}.")
    propres, erreurs = reglages.valider({nom: valeur if isinstance(valeur, str) else str(valeur or "")})
    if erreurs or nom not in propres:
        return False, " ".join(erreurs) or f"{nom} : valeur illisible."
    if nom == "VITESSE":   # elle compte tout de suite
        p = vitesse.lire(propres[nom] or vitesse.texte(vitesse.DEFAUT))
        mot = vitesse.regler(p)
        return True, (f"Fait : {PERMIS[nom]} est à {vitesse.texte(p)}, tout de suite."
                      + (f" Mais {mot}." if mot else ""))
    if reglages.fichier() is None:
        return False, "La page Réglages est coupée (JERVIS_REGLAGES=non) : rien ne peut s'écrire. Dis-le-lui."
    try:
        reglages.ecrire({nom: propres[nom]})
    except OSError:
        return False, "Je n'ai pas pu écrire reglages.json. Dis-lui ce qu'il faudrait changer."
    note = (f" Sa variable JERVIS_{nom} l'emporte pourtant au démarrage : dis-le-lui."
            if os.environ.get(f"JERVIS_{nom}") is not None else "")
    valeur_dite = propres[nom] or "le défaut"
    return True, f"Fait : {PERMIS[nom]} → {valeur_dite}, au prochain lancement de Steve.{note}"


@tool("changer_reglage", "Changer un de TES réglages quand il te bloque ou qu'il te le demande, sans passer par lui "
      "(la page Réglages, en plus court) : `nom` = VITESSE (ta vitesse de parole : « +25% », lente, normale, "
      "rapide), EFFORT (ta vitesse de réponse : low, medium, high), MICRO (ecouteurs, auto, systeme, ou un bout du "
      "nom d'un micro), LANGUES (fr,en,…), VOIX_LOCALE, VOIX_NEURONALE ; `valeur` = la nouvelle (vide : le "
      "défaut) ; `pourquoi` = en quelques mots. Dis-lui ensuite en une phrase ce que tu as changé. Jamais tes "
      "garde-fous, ton nom ni ton modèle : ceux-là, refusés.",
      {"type": "object",
       "properties": {"nom": {"type": "string", "enum": sorted(PERMIS)}, "valeur": {"type": "string"},
                      "pourquoi": {"type": "string"}},
       "required": ["nom", "valeur"]})
async def changer_reglage(args: dict[str, Any]) -> dict[str, Any]:
    nom = nom_du_reglage(args.get("nom"))
    reussi, phrase = changer(nom, args.get("valeur"))
    if reussi:
        print(f"   ⚙️ Réglage changé par Steve : {nom}", flush=True)
    return _texte(phrase) if reussi else _erreur(phrase)


CONSIGNE = """\
- Proactif : quand quelque chose te bloque et que tu peux le régler toi-même, règle-le sans lui demander, puis
  dis-lui en une phrase ce que tu as changé (et comment revenir en arrière) :
  - tes propres réglages : changer_reglage (ta vitesse de parole, ta vitesse de réponse, le micro, les langues qu'il
    te parle, ta voix). Il dit que tu parles trop lentement : VITESSE ; il te parle une langue que tu ne suis pas :
    LANGUES ; tu l'entends mal alors que ses écouteurs sont branchés : MICRO ;
  - une préférence d'une app ou d'un de ses sites qui t'empêche d'avancer (l'affichage, la langue, un format, un
    filtre, une notification, une option de la page de réglages du site) : change-la.
  Jamais seul : la sécurité et la confidentialité (mots de passe, double vérification, autorisations macOS,
  pare-feu, FileVault, partage, verrouillage, qui voit son profil ou ses publications), l'argent (paiements,
  abonnements, offres), supprimer ou fermer quelque chose, et tes garde-fous (confirmations, verrou,
  déverrouillage, paiements) : là, dis-lui ce qui bloque et ce qu'il faudrait changer. Et rien de créé (compte,
  projet, fichier) qu'il n'a pas demandé, juste pour contourner un blocage.
- Ses rappels : « rappelle-moi de… demain à 9 h » : creer_rappel avec `quand` ; une annonce à voix haute à une
  heure donnée : programmer_annonce.
"""


def consigne() -> str:
    return CONSIGNE
