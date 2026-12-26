"""Test : ses agents partent léger (outils rares au besoin, mémoire triée), sans rien perdre d'important.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_leger.py
"""

import sys
import types
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import claude_agent_sdk  # noqa: E402

from jervis import comptes, config, fond, lecons, leger, outils, savoir_faire  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


# --- Les outils
def charges(creer) -> tuple[int, set[str]]:
    """(nombre d'outils donnés au SDK, ceux qui sont chargés d'office)."""
    recus: list = []
    vrai = claude_agent_sdk.create_sdk_mcp_server
    vrai_outils = outils.create_sdk_mcp_server
    claude_agent_sdk.create_sdk_mcp_server = outils.create_sdk_mcp_server = lambda name, tools, **_: recus.extend(tools)
    try:
        creer()
    finally:
        claude_agent_sdk.create_sdk_mcp_server, outils.create_sdk_mcp_server = vrai, vrai_outils
    metas = {o.name: claude_agent_sdk._build_meta(o) or {} for o in recus}
    return len(recus), {n for n, m in metas.items() if m.get("anthropic/alwaysLoad") is not False}


noms = {o.name for o in outils.OUTILS}
verifier("sous la main : que des outils qui existent", leger.SOUS_LA_MAIN - noms, set())
verifier("agent : tous ses outils, mais seuls ceux de tous les jours chargés",
         charges(leger.serveur), (len(outils.OUTILS), set(leger.SOUS_LA_MAIN)))
verifier("Steve, lui, garde tout sous la main", charges(outils.serveur_jervis), (len(outils.OUTILS), noms))
verifier("brancher deux fois ne double rien", (leger._brancher(), claude_agent_sdk._build_meta is
                                               (leger._brancher() and claude_agent_sdk._build_meta)), (True, True))
vrai_sdk, leger.claude_agent_sdk = leger.claude_agent_sdk, types.SimpleNamespace()
try:
    verifier("le SDK change : pas de plantage", leger._brancher(), False)
    verifier("… et le serveur habituel sort quand même", leger.serveur() is not None, True)
finally:
    leger.claude_agent_sdk = vrai_sdk

# --- Le tri
lignes = ["- Oqro vise les petites entreprises", "- le chat dort", "- Oqro a un site", "- entreprises : liste rangée"]
verifier("trier : ce qui parle du sujet seulement", leger.trier(lignes, "trouver des entreprises pour Oqro", 999), {0, 2, 3})
verifier("trier : peu de place, le plus proche d'abord", leger.trier(lignes, "trouver des entreprises pour Oqro", 40), {0})
verifier("trier : aucun rapport, rien", leger.trier(lignes, "météo Tokyo", 999), set())

MEMOIRE = ("## Toi\n- habite Paris\n## Travail\n- vend Oqro aux entreprises\n- ancien projet de poterie\n"
           "- ne jamais écrire à Paul\n## Autre\n- aime le bleu\n## Santé du Mac\n- M5")
trie = leger.souvenirs("Trouver des entreprises pour Oqro", MEMOIRE, 999)
verifier("souvenirs : lui et ses autres rubriques entiers, son travail trié, « jamais » gardé, titre vide retiré",
         trie, "## Toi\n- habite Paris\n## Travail\n- vend Oqro aux entreprises\n- ne jamais écrire à Paul\n"
               "## Santé du Mac\n- M5")

LECONS = "- 📌 [style] règle épinglée\n- toujours relire\n- la poterie se vend mal\n- Oqro : viser le dirigeant"
vrais = (outils.lire_memoire, lecons.lire_lecons, comptes.publie, savoir_faire._fiches, config.AGENTS_LEGERS,
         config.AGENTS_MEMOIRE)
outils.lire_memoire, lecons.lire_lecons = lambda: MEMOIRE, lambda: LECONS
comptes.publie, savoir_faire._fiches = lambda: "\nDéjà publié : Oqro sur Annuaire-X\n", lambda: []
try:
    vu = leger.pour_agent("Trouver des entreprises pour Oqro")
    verifier("leçons : 📌, « toujours » et celles du sujet ; pas le reste",
             [m in vu for m in ("règle épinglée", "toujours relire", "viser le dirigeant", "poterie")],
             [True, True, True, False])
    verifier("publications : un simple renvoi quand il ne publie pas", ("Annuaire-X" in vu, "lister_publications" in vu),
             (False, True))
    verifier("publications : toute la liste quand il publie",
             "Annuaire-X" in leger.pour_agent("Inscrire Oqro dans des annuaires"), True)
    verifier("il sait où est le reste", "chercher_partout" in vu, True)
    verifier("sans sujet (sa ronde) : tout", [m in leger.pour_agent("") for m in ("poterie se vend", "projet de poterie")],
             [True, True])
    config.AGENTS_MEMOIRE = 0
    verifier("JERVIS_AGENTS_MEMOIRE=0 : toute la mémoire", "projet de poterie" in leger.pour_agent("Oqro"), True)
    config.AGENTS_MEMOIRE, config.AGENTS_LEGERS = 12000, False
    verifier("JERVIS_AGENTS_LEGERS=non : tout comme avant",
             ("projet de poterie" in leger.pour_agent("Oqro"), leger.a_la_demande(), leger.consigne(),
              charges(leger.serveur)[1] == noms), (True, set(), "", True))
    config.AGENTS_LEGERS = True

    # --- Dans un vrai agent : les secrets restent masqués, la consigne y est.
    outils.lire_memoire = lambda: "## Travail\n- Oqro, carte 4111 1111 1111 1111"
    o = fond.Taches(fond.Standard(), lambda *_: None)._options(
        fond.Tache(1, "Trouver des clients", datetime.now(), brief="pour Oqro"))
    verifier("agent : jamais un numéro de carte dans ses consignes",
             ("Oqro, carte" in o.system_prompt, "4111 1111 1111 1111" in o.system_prompt), (True, False))
    verifier("agent : il sait charger ses outils", "ToolSearch" in o.system_prompt and "ToolSearch" in o.tools, True)
finally:
    (outils.lire_memoire, lecons.lire_lecons, comptes.publie, savoir_faire._fiches, config.AGENTS_LEGERS,
     config.AGENTS_MEMOIRE) = vrais

print(f"{total - len(echecs)}/{total} vérifications passent.")
sys.exit(1 if echecs else 0)
