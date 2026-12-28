"""Les agents de fond : plusieurs en parallèle, ce que chacun fait, leur histoire, et ce que voit le tableau de bord.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_fond.py

Sans Claude ni réseau : un faux client joue les messages (un outil lancé, puis le résultat).
"""

import asyncio
import os
import tempfile
import threading
import types
from pathlib import Path

threading.Timer(30, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from claude_agent_sdk import AssistantMessage, RateLimitEvent, ResultMessage, TextBlock, ToolUseBlock  # noqa: E402
from claude_agent_sdk.types import RateLimitInfo  # noqa: E402

from jervis import archives, compteur, config, fond, savoir_faire, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


# --- 1. Ce qu'un agent est en train de faire, dit en français --------------------------------------------------
for nom, entree, attendu in [
    ("WebSearch", {"query": "fondateurs fintech Paris"}, "cherche sur le web : fondateurs fintech Paris"),
    ("WebFetch", {"url": "https://exemple.fr"}, "lit une page web : https://exemple.fr"),
    ("Bash", {"command": "ls"}, "lance une commande"),
    ("Write", {"file_path": "/x"}, "écrit un fichier"),
    ("mcp__claude_ai_Gmail__trash_thread", {}, "Gmail · mail à la corbeille"),
    ("mcp__navigateur__browser_navigate", {"url": "https://linkedin.com"}, "Navigateur · ouvre une page · https://linkedin.com"),
]:
    verifier(f"action : {nom}", fond.decrire_action(nom, entree), attendu)
verifier("action : une entrée qui n'est pas un dict", fond.decrire_action("Bash", None), "lance une commande")
verifier("action : une très longue requête est coupée",
         len(fond.decrire_action("WebSearch", {"query": "x" * 500})), len("cherche sur le web : ") + 60)

# --- 2. Un faux client ---------------------------------------------------------------------------------------------
barrieres: dict[str, asyncio.Event] = {}


class FauxClient:
    def __init__(self, options=None) -> None:
        self.brief = ""

    async def connect(self) -> None: ...
    async def disconnect(self) -> None: ...
    async def query(self, brief: str) -> None:
        self.brief = brief

    async def receive_response(self):
        yield AssistantMessage([ToolUseBlock("1", "WebSearch", {"query": self.brief})], "m")
        yield AssistantMessage([ToolUseBlock("2", "mcp__navigateur__browser_navigate", {"url": "https://a.fr"})], "m")
        if self.brief in barrieres:
            await barrieres[self.brief].wait()
        if self.brief == "casse":
            raise RuntimeError("boum")
        yield AssistantMessage([TextBlock("brouillon")], "m")
        usage = {"m": {"inputTokens": 1200, "cacheCreationInputTokens": 300, "cacheReadInputTokens": 90000, "outputTokens": 500}}
        yield ResultMessage("success", 1, 1, False, 1, "s", result=f"résultat de {self.brief}",
                            model_usage=usage if self.brief == "jetons" else None)


async def sans_connecteurs(*_a, **_k) -> None: ...

fond.ClaudeSDKClient = FauxClient
config.FOND_COMPTES = False  # pas de copie de ton vrai navigateur ici (tests/test_attente.py la teste)
savoir_faire.DOSSIER = Path(tempfile.mkdtemp()) / "savoir-faire"  # jamais tes vraies recettes dans leurs briefs
fond.preparer_connecteurs = sans_connecteurs
compteur.noter = lambda *_a, **_k: None  # ne pas écrire dans les vraies dépenses
_vraies_options = fond.Taches._options
fond.Taches._options = lambda self, tache: None
fond.lot.memoire_libre_go = lambda: 16.0                # la mémoire du Mac qui teste ne décide de rien
_bac = Path(tempfile.mkdtemp())
fond.TACHES_VIVANTES = _bac / "taches_vivantes.json"   # jamais la vraie liste des agents de Steve qui tournent
fond.DUREES = _bac / "durees_agents.json"               # ni ses vraies durées d'agents
archives.FICHIER = _bac / "agents_finis.jsonl"          # ni ses vrais comptes rendus


async def main() -> None:
    standard = fond.Standard()
    journal: list[str] = []
    taches = fond.Taches(standard, journal.append)
    verifier("plafond par défaut : douze agents à la fois", config.TACHES_MAX, 12)
    verifier("rien au départ (voix)", taches.lister(), "Aucune tâche en cours.")
    verifier("rien au départ (tableau)", taches.etat(), [])
    verifier("bilan au départ", taches.bilan(), {"lancees": 0, "finies": 0, "echecs": 0, "annulees": 0, "en_cours": 0})

    config.TACHES_MAX = 3
    for brief in ("alpha", "bravo"):
        barrieres[brief] = asyncio.Event()
        taches.lancer(f"Tâche {brief}", brief)
    await asyncio.sleep(0.05)

    etat = taches.etat()
    verifier("deux agents en parallèle", [(t["numero"], t["statut"]) for t in etat], [(1, "en cours"), (2, "en cours")])
    verifier("chacun a son action en cours", {t["action"] for t in etat}, {"Navigateur · ouvre une page · https://a.fr"})
    verifier("et son nombre d'étapes", [t["etapes"] for t in etat], [2, 2])
    verifier("la voix décrit chacun", [("en ce moment : Navigateur" in ligne) for ligne in taches.lister().splitlines()],
             [True, True])

    bravo = next(t for t in taches._taches.values() if t.titre == "Tâche bravo")
    bravo.attend = "j'envoie le mail à Paul ?"   # ce que fait sa confirmation pendant qu'il attend ta réponse
    par_titre = {t["titre"]: t for t in taches.etat()}
    verifier("le tableau montre l'agent qui attend ta réponse",
             (par_titre["Tâche bravo"]["attend"], par_titre["Tâche bravo"]["action"]),
             (True, "attend ta réponse : j'envoie le mail à Paul ?"))
    verifier("les autres travaillent", par_titre["Tâche alpha"]["attend"], False)
    verifier("la voix le dit aussi", "en ce moment : attend ta réponse : j'envoie le mail à Paul ?" in taches.lister(), True)
    bravo.attend = ""
    verifier("ta réponse donnée, il reprend son action", next(t["action"] for t in taches.etat() if t["titre"] == "Tâche bravo"),
             "Navigateur · ouvre une page · https://a.fr")

    barrieres["casse"] = asyncio.Event()
    taches.lancer("Tâche cassée", "casse")
    ronde = taches.lancer("Quatrième", "delta", au_rapport=lambda _r: None)
    verifier("le plafond est respecté : une passe de boucle est refusée", ronde.startswith("Déjà 3 tâches"), True)
    verifier("un refus ne crée pas d'agent", len(taches.etat()), 3)

    barrieres["alpha"].set()  # alpha finit bien
    barrieres["casse"].set()  # celle-là plante
    await asyncio.sleep(0.1)
    par_titre = {t["titre"]: t for t in taches.etat()}
    verifier("alpha est finie", par_titre["Tâche alpha"]["statut"], "finie")
    verifier("le bilan compte les agents (3 lancés, 1 fini, 1 en échec, 1 en cours)", taches.bilan(),
             {"lancees": 3, "finies": 1, "echecs": 1, "annulees": 0, "en_cours": 1})
    verifier("chaque agent a son nombre de jetons (0 : le faux client n'en annonce aucun)",
             [t["jetons"] for t in taches.etat()], [0, 0, 0])
    verifier("elle ne fait plus rien", par_titre["Tâche alpha"]["action"], "")
    verifier("elle garde sa durée et son heure de fin", (par_titre["Tâche alpha"]["secondes"] >= 0,
                                                         par_titre["Tâche alpha"]["fini_il_y_a"] is not None), (True, True))
    verifier("la cassée est en échec", par_titre["Tâche cassée"]["statut"], "échec")
    verifier("bravo tourne toujours", par_titre["Tâche bravo"]["statut"], "en cours")
    verifier("les vivants d'abord, puis les finis", [t["statut"] for t in taches.etat()][0], "en cours")

    textes = [standard.prendre().texte, standard.prendre().texte]
    verifier("Steve est prévenu de la réussite", any("résultat de alpha" in t for t in textes), True)
    verifier("Steve est prévenu de l'échec", any("a échoué" in t for t in textes), True)

    verifier("la voix cite aussi les terminées", "Terminées récemment" in taches.lister(), True)
    verifier("annuler bravo", taches.annuler(2), "Tâche « Tâche bravo » annulée.")
    verifier("annuler une tâche déjà partie", taches.annuler(2).startswith("Pas de tâche"), True)
    await asyncio.sleep(0.05)
    statuts = sorted(t["statut"] for t in taches.etat())
    verifier("bravo est annulée, une seule fois dans l'histoire", statuts, ["annulée", "finie", "échec"])
    verifier("plus aucun vivant", "en cours" in statuts, False)
    verifier("annulée = pas d'annonce", standard.en_attente(), False)

    verifier("le bilan final : l'annulation compte, une seule fois", taches.bilan(),
             {"lancees": 3, "finies": 1, "echecs": 1, "annulees": 1, "en_cours": 0})
    ecran_bilan = tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None, taches=taches))
    verifier("le tableau montre le bilan", ecran_bilan._bilan_agents()["lancees"], 3)
    verifier("sans agents branchés, pas de bilan",
             tableau.Tableau(types.SimpleNamespace(nom="v", oreilles=None))._bilan_agents(), {})
    verifier("un bilan qui plante ne casse pas la page",
             tableau.Tableau(types.SimpleNamespace(nom="v", oreilles=None, taches=types.SimpleNamespace(bilan=lambda: 1 / 0)))
             ._bilan_agents(), {})

    taches.lancer("Tâche jetons", "jetons")
    await asyncio.sleep(0.1)
    jetons = next(t["jetons"] for t in taches.etat() if t["titre"] == "Tâche jetons")
    verifier("les jetons d'un agent : ce qu'il a lu et écrit (le cache relu n'est pas compté)", jetons, 1200 + 300 + 500)
    standard.prendre()

    taches._histoire.clear()
    for i in range(12):
        taches._histoire.appendleft(fond.Tache(i, f"t{i}", fond.datetime.now(), statut="finie", fin=fond.datetime.now()))
    verifier("l'histoire est bornée", len(taches.etat()), 8)

    # --- 3. Ce que le tableau de bord en voit ---------------------------------------------------------------
    ecran = tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None, taches=taches))
    verifier("le tableau montre les agents", len(ecran._agents()), 8)
    verifier("sans agents branchés, une liste vide", tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None))._agents(), [])
    verifier("un agent qui plante en se lisant ne casse pas la page",
             tableau.Tableau(types.SimpleNamespace(nom="v", oreilles=None, taches=types.SimpleNamespace(etat=lambda: 1 / 0)))._agents(), [])

    # --- 4. Le × d'un agent sur le tableau de bord (un autre fil que Steve) -------------------------------------
    barrieres["charlie"] = asyncio.Event()
    taches.lancer("Tâche charlie", "charlie")
    await asyncio.sleep(0.05)
    numero = next(t["numero"] for t in taches.etat() if t["titre"] == "Tâche charlie")
    verifier("le × : l'action est reconnue", callable(ecran.action(f"annuler-agent-{numero}")), True)
    verifier("une action inventée n'existe pas", (ecran.action("annuler-agent-x"), ecran.action("annuler-agent-1;rm"),
                                                  ecran.action("rm -rf")), (None, None, None))
    verifier("sans agents branchés, pas de ×", tableau.Tableau(types.SimpleNamespace(nom="v", oreilles=None)).action("annuler-agent-1"), None)
    await asyncio.to_thread(ecran.action(f"annuler-agent-{numero}"))
    await asyncio.sleep(0.1)
    verifier("charlie est annulée par le fil du serveur", next(t["statut"] for t in taches.etat() if t["titre"] == "Tâche charlie"),
             "annulée")
    verifier("un numéro qui n'existe pas", taches.annuler_depuis_un_fil(999), False)
    # Le « et ses agents » sous STOP : tous ceux qui tournent sont annulés, depuis le fil du serveur.
    barrieres["delta"], barrieres["echo"] = asyncio.Event(), asyncio.Event()
    taches.lancer("Tâche delta", "delta")
    taches.lancer("Tâche echo", "echo")
    await asyncio.sleep(0.05)
    avant = taches.nombre()
    verifier("STOP et ses agents : il les compte tous", (avant >= 2, await asyncio.to_thread(taches.annuler_tout_depuis_un_fil)),
             (True, avant))
    await asyncio.sleep(0.1)
    verifier("STOP et ses agents : plus aucun ne tourne", taches.nombre(), 0)
    ecran.actions["pause"] = lambda: None
    verifier("les boutons de la barre marchent toujours", callable(ecran.action("pause")), True)

    # --- 5. Une question restée sans réponse ne traîne pas dans la file ------------------------------------------
    verifier("sans réponse, c'est non (et la question est retirée)",
             (await standard.demander("j'envoie ?", delai=0.05), standard.en_attente(), standard.sonnerie.is_set()),
             (False, False, False))
    config.QUESTION_FOND_S = 0.05
    verifier("le délai par défaut vient de JERVIS_QUESTION_FOND_S", await standard.demander("je supprime ?"), False)
    question = asyncio.ensure_future(standard.demander("je publie ?", delai=10))
    await asyncio.sleep(0.01)
    verifier("la question attend Steve", standard.en_attente(("question",)), True)
    question.cancel()   # sa tâche est annulée pendant qu'elle attend ta réponse
    await asyncio.sleep(0.01)
    verifier("tâche annulée : la question n'est plus posée", standard.en_attente(), False)

    # --- 6. La petite fenêtre flottante : le fil d'un agent, tes consignes, « consigne lue » ---------------------
    barrieres["foxtrot"] = asyncio.Event()
    taches.lancer("Tâche foxtrot", "foxtrot")
    await asyncio.sleep(0.05)
    fil = taches.fil()
    verifier("fenêtre : par défaut, le plus récent en cours", (fil["agent"]["titre"], fil["agent"]["statut"]),
             ("Tâche foxtrot", "en cours"))
    verifier("fenêtre : en cours d'abord dans la liste", fil["agents"][0]["titre"], "Tâche foxtrot")
    verifier("fenêtre : ses outils, ligne à ligne", [e["genre"] for e in fil["evenements"]], ["outil", "outil"])
    verifier("fenêtre : le détail de l'outil", fil["evenements"][0]["texte"], "cherche sur le web : foxtrot")
    verifier("fenêtre : depuis une ligne, seulement la suite",
             [e["i"] for e in taches.fil(depuis=fil["evenements"][0]["i"])["evenements"]], [fil["evenements"][1]["i"]])
    numero = fil["agent"]["numero"]
    verifier("fenêtre : on peut lui parler", fil["agent"]["peut_dire"], True)
    await asyncio.to_thread(taches.dire_depuis_un_fil, numero, "plus grand, au milieu")
    await asyncio.sleep(0.02)
    a = taches.fil(numero)["agent"]
    verifier("fenêtre : consigne envoyée, pas encore lue", (a["envoyes"], a["lus"]), (1, 0))
    verifier("fenêtre : ta consigne dans son fil", taches.fil(numero)["evenements"][-1]["genre"], "toi")
    foxtrot = taches._taches[numero]
    verifier("fenêtre : elle attend dans sa boîte", foxtrot.messages, ["plus grand, au milieu"])
    barrieres["foxtrot"].set()
    await asyncio.sleep(0.1)
    fil = taches.fil(numero)
    verifier("fenêtre : fini → plus de consigne possible, et une ligne de fin",
             (fil["agent"]["peut_dire"], fil["evenements"][-1]["genre"], fil["evenements"][-1]["texte"]),
             (False, "fin", "finie"))
    verifier("fenêtre : ce qu'il a écrit est dans le fil", "texte" in [e["genre"] for e in fil["evenements"]], True)
    standard.prendre()
    t = fond.Tache(99, "longue", fond.datetime.now())
    for _k in range(fond.FIL_MAX + 20):
        t.noter("outil", "x" * 2000)
    verifier("fenêtre : le fil est borné, ses numéros ne reculent pas",
             (len(t.fil), t.fil[0]["i"], t.fil[-1]["i"], len(t.fil[-1]["texte"])),
             (fond.FIL_MAX, 21, fond.FIL_MAX + 20, fond.FIL_TEXTE))
    verifier("fenêtre : le détail d'une commande masque ses secrets",
             "abc123secret" in fond.detail_terminal("Bash", {"command": "curl -H 'Authorization: Bearer abc123secret' x"}),
             False)
    verifier("fenêtre : un numéro inconnu → le plus récent", taches.fil(12345)["agent"]["numero"] is not None, True)
    verifier("fenêtre : sans agent du tout", fond.Taches(fond.Standard()).fil(), {"agents": [], "agent": None, "evenements": []})
    ecran = tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None, taches=taches))
    verifier("fenêtre : le tableau passe le fil et l'agent demandé", (ecran.fil_agent(None, 0)["agent"]["titre"],
                                                                      ecran.fil_agent(None, 0)["demande"]),
             ("Tâche foxtrot", {"n": None, "v": 0}))
    verifier("fenêtre : un fil qui plante ne casse pas la fenêtre",
             tableau.Tableau(types.SimpleNamespace(nom="v", oreilles=None, taches=types.SimpleNamespace(fil=lambda *_: 1 / 0)))
             .fil_agent(None, 0)["agent"], None)
    verifier("fenêtre : pas de serveur, rien n'est ouvert", (ecran.ouvrir_fenetre(3), ecran.fenetre_demande), ("", {"n": None, "v": 0}))
    verifier("fenêtre : sans source, pas de compilation",
             tableau.construire_fenetre(Path(tempfile.mkdtemp()) / "absent.swift", Path(tempfile.mkdtemp()) / "x.app"), None)


    # --- 7. Combien de temps il lui reste : d'après ses étapes et les agents semblables déjà finis --------------
    verifier("estimation : sans aucun agent fini, rien", fond.estimer("Vols Lisbonne", "", 60, 3, [])["pourcent"], None)
    passes = [{"titre": "Vols pas chers Lisbonne mars", "recette": "", "secondes": 600, "etapes": 20},
              {"titre": "Vols Lisbonne pas chers", "recette": "", "secondes": 800, "etapes": 30},
              {"titre": "Écrire un mail à Paul", "recette": "", "secondes": 60, "etapes": 2}]
    verifier("estimation : les semblables par les mots du titre",
             [d["secondes"] for d in fond.semblables("Vols pas chers vers Lisbonne", "", passes)], [600, 800])
    e = fond.estimer("Vols pas chers vers Lisbonne", "", 350, 12, passes)   # médiane 700 s, 25 étapes : 50 % / 48 %
    verifier("estimation : le temps et les étapes comptent pour moitié", (e["pourcent"], e["habituel"], e["semblables"]),
             (49, 700, 2))
    verifier("estimation : le temps restant", e["restant"], int(700 * (1 - (350 / 700 + 12 / 25) / 2)))
    verifier("estimation : dite en clair", fond.dire_estimation(e).startswith("encore environ 6 min (49 %, d'après 2 agents"), True)
    e = fond.estimer("Vols pas chers vers Lisbonne", "", 2000, 40, passes)
    verifier("estimation : plus long que d'habitude, on ne promet rien", (e["pourcent"], e["restant"]), (95, None))
    verifier("estimation : … et on le dit", fond.dire_estimation(e), "plus long que d'habitude (12 min d'habitude)")
    verifier("estimation : jamais 100 % avant la fin", fond.estimer("Vols Lisbonne pas chers", "", 699, 29, passes)["pourcent"] <= 95, True)
    verifier("estimation : rien de semblable mais assez d'agents → la durée habituelle",
             fond.estimer("Ranger mes photos", "", 10, 1, passes)["base"], "la durée habituelle de ses agents")
    verifier("estimation : la même recette passe avant les mots",
             [d["secondes"] for d in fond.semblables("Autre chose", "Postuler Ashby",
                                                    [*passes, {"titre": "x", "recette": "Postuler Ashby", "secondes": 99}])], [99])

    t = fond.Taches(fond.Standard(), journal.append)
    barrieres["golf"] = asyncio.Event()
    t.lancer("Vols pas chers vers Lisbonne", "golf")
    await asyncio.sleep(0.05)
    verifier("durées : le fichier est vide au départ", fond.lire_durees(), [])
    t._taches[1].debut -= fond.timedelta(seconds=30)   # une vraie durée (moins d'une seconde ne compte pas)
    barrieres["golf"].set()
    await asyncio.sleep(0.1)
    verifier("durées : un agent fini est noté (titre, étapes)", [(d["titre"], d["etapes"]) for d in fond.lire_durees()],
             [("Vols pas chers vers Lisbonne", 2)])
    fond.DUREES.write_text(__import__("json").dumps(passes), encoding="utf-8")
    t2 = fond.Taches(fond.Standard(), journal.append)
    barrieres["hotel"] = asyncio.Event()
    t2.lancer("Vols pas chers Lisbonne avril", "hotel")
    await asyncio.sleep(0.05)
    carte = t2.etat()[0]
    verifier("tableau : l'estimation est dans la carte", (carte["estimation"]["semblables"], carte["estimation"]["pourcent"] > 0),
             (2, True))
    verifier("fenêtre : l'estimation est dans le fil", t2.fil()["agent"]["estimation"]["habituel"], 700)
    verifier("voix : taches_en_cours dit le temps restant", "encore environ" in t2.lister(), True)
    verifier("menu : en cours, avec le temps restant", ("encore ~" in t2.entrees_menu()[0][1], t2.entrees_menu()[0][0]), (True, 1))
    agent = t2._taches[1]

    # --- 8. Réactif comme Steve : une consigne est lue au plus tôt, et « où il en est » répond tout de suite -------
    crochets = t2.crochets_consignes(agent)
    avant, rate, fin = (crochets[k][0].hooks[0] for k in ("PreToolUse", "PostToolUseFailure", "Stop"))
    verifier("crochets : sans consigne, l'outil part", await avant({"tool_name": "Bash"}, "1", None), {})
    verifier("crochets : l'heure de départ de l'outil est notée", (agent.outil_depuis is not None, agent.outil_nom), (True, "Bash"))
    agent.outil_depuis -= 125
    verifier("statut : un outil long est dit, tout de suite", agent.secondes_outil() >= 125 and "(depuis 2 min)" in t2.lister(), True)
    verifier("statut : le tableau le voit aussi", t2.etat()[0]["outil_secondes"] >= 125, True)
    verifier("dire : honnête quand un outil long la retarde", "depuis 2 min : il la lira dès que" in t2.dire(1, "ajoute Porto"), True)
    verifier("statut : la consigne pas encore lue est comptée", "1 consigne(s) pas encore lue(s)" in t2.lister(), True)
    r = await rate({"tool_name": "Bash"}, "1", None)
    contexte = r["hookSpecificOutput"]["additionalContext"]
    verifier("crochets : lue même après un outil en échec",
             ("ajoute Porto" in contexte, agent.code in contexte, agent.lus, agent.messages, agent.outil_depuis),
             (True, True, 1, [], None))
    verifier("dire : sans outil long, il la lit tout de suite", "dans quelques secondes" in t2.dire(1, "pas de low cost"), True)
    r = await avant({"tool_name": "WebSearch"}, "2", None)
    sortie = r["hookSpecificOutput"]
    verifier("crochets : une consigne en attente passe AVANT le prochain outil (qui ne part pas)",
             (sortie["permissionDecision"], "pas de low cost" in sortie["permissionDecisionReason"], agent.lus), ("deny", True, 2))
    verifier("crochets : puis l'outil repart normalement", await avant({"tool_name": "WebSearch"}, "3", None), {})
    verifier("crochets : ses sous-agents ne mangent pas la consigne",
             (t2.dire(1, "en euros").startswith("Dit"), await avant({"tool_name": "Bash", "agent_id": "a1"}, "4", None), agent.messages),
             (True, {}, ["en euros"]))
    r = await fin({}, None, None)
    verifier("crochets : il croyait avoir fini → il lit et continue", (r.get("decision"), "en euros" in r.get("reason", "")), ("block", True))
    verifier("crochets : rien en attente → il peut finir", await fin({}, None, None), {})
    verifier("fenêtre : chaque consigne lue a sa ligne", len([e for e in agent.fil if e["genre"] == "lu"]), 3)
    barrieres["hotel"].set()
    await asyncio.sleep(0.1)
    verifier("menu : fini, avec son statut", t2.entrees_menu()[0][1].endswith("(finie)"), True)

    # --- 9. L'icône d'un agent sur le tableau de bord : sa fenêtre flottante -----------------------------------
    ouvertes = []
    ecran = tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None, taches=t2))
    ecran.ouvrir_fenetre = lambda n=None: ouvertes.append(n) or "ok"
    verifier("icône : l'action est reconnue", callable(ecran.action("fenetre-agent-7")), True)
    verifier("icône : une action inventée n'existe pas", (ecran.action("fenetre-agent-x"), ecran.action("fenetre-agent-1;ls")), (None, None))
    ecran.action("fenetre-agent-7")()
    await asyncio.sleep(0.1)
    verifier("icône : elle ouvre la fenêtre sur cet agent (dans un fil à part)", ouvertes, [7])
    page = tableau.PAGE.read_text(encoding="utf-8")
    verifier("icône : présente sur la carte de chaque agent", ("fenetre-agent-" in page, "Ouvrir sa fenêtre flottante" in page), (True, True))
    fen = tableau.FENETRE.read_text(encoding="utf-8")
    verifier("fenêtre : elle montre le temps restant et la jauge", ('id="avance"' in fen, "encore ~" in fen, "Consigne lue" in fen),
             (True, True, True))



def reprise_apres_redemarrage() -> None:
    """Les agents coupés par un redémarrage : en attente de ton « reprends », pas relancés d'un coup."""
    import json
    from datetime import datetime, timedelta
    maintenant = datetime.now()
    notees = [{"titre": "Vols Lisbonne", "brief": "cherche", "session": "s1", "debut": maintenant.isoformat()},
              {"titre": "Mails YC", "brief": "écris", "session": "s2", "debut": maintenant.isoformat()},
              {"titre": "Trop vieille", "brief": "x", "session": "", "debut": (maintenant - timedelta(hours=13)).isoformat()}]
    lancees: list[str] = []

    def nouvelles() -> fond.Taches:
        fond.TACHES_VIVANTES.write_text(json.dumps(notees), encoding="utf-8")
        t = fond.Taches(fond.Standard(), lambda _l: None)
        t.lancer = lambda titre, brief, **k: lancees.append(titre) or "lancée"
        return t

    config.REPRISE_TACHES = "demande"
    t = nouvelles()
    verifier("reprise (demande) : rien ne repart au démarrage", (t.reprendre(), lancees), (0, []))
    verifier("reprise (demande) : taches_en_cours les montre", "Vols Lisbonne" in t.lister() and "Trop vieille" not in t.lister(), True)
    verifier("reprise (demande) : gardées sur le disque pour le prochain démarrage",
             [x["titre"] for x in json.loads(fond.TACHES_VIVANTES.read_text(encoding="utf-8"))], ["Vols Lisbonne", "Mails YC"])
    verifier("reprise (demande) : « reprends mes tâches »", (t.reprendre_coupees().startswith("2 tâche(s) relancée(s)"), lancees),
             (True, ["Vols Lisbonne", "Mails YC"]))
    verifier("reprise (demande) : une seule fois", t.reprendre_coupees(), "Aucune tâche coupée en attente.")
    lancees.clear()
    config.REPRISE_TACHES = "oui"
    verifier("reprise (oui) : relancées tout de suite", (nouvelles().reprendre(), lancees), (2, ["Vols Lisbonne", "Mails YC"]))
    lancees.clear()
    config.REPRISE_TACHES = "non"
    t = nouvelles()
    verifier("reprise (non) : oubliées", (t.reprendre(), lancees, t.reprendre_coupees()), (0, [], "Aucune tâche coupée en attente."))
    config.REPRISE_TACHES = "demande"


async def agents_coupes() -> None:
    """Un agent coupé en plein travail (serveur occupé, abonnement épuisé) repart tout seul, sans rien refaire à l'aveugle."""
    import time
    from datetime import datetime, timedelta
    from claude_agent_sdk import CLIConnectionError
    essais: list[tuple[str, str | None]] = []   # (brief reçu, session reprise)
    scenario: list = []

    class Client(FauxClient):
        def __init__(self, options=None) -> None:
            self.session = options

        async def receive_response(self):
            essais.append((self.brief, self.session))
            etape = scenario.pop(0)
            if etape.get("agit", True):
                yield AssistantMessage([ToolUseBlock("1", "WebSearch", {"query": "x"})], "m")
            if "avis" in etape:
                yield etape["avis"]
            if "leve" in etape:
                raise etape["leve"]
            yield ResultMessage("success", 1, 1, etape.get("erreur", False), 1, etape.get("session", "s9"),
                                result=etape.get("texte", "tout est fait"), api_error_status=etape.get("code"))

    vrais = (fond.ClaudeSDKClient, fond.PAUSES_S, fond.fin_de_limite, compteur.LIMITES, fond.Taches._options, fond.Taches._patienter)
    fond.ClaudeSDKClient, fond.PAUSES_S, compteur.LIMITES = Client, (0,), _bac / "limites.json"
    fond.Taches._options = lambda self, tache: tache.session or None
    occupe = {"erreur": True, "code": 529, "texte": "API Error: 529 Overloaded"}
    limite = {"texte": "You've hit your 5-hour limit · resets 7:30pm"}

    async def jouer(*etapes, **options):
        essais.clear()
        scenario[:] = etapes
        standard, journal = fond.Standard(), []
        taches = fond.Taches(standard, journal.append)
        taches.lancer("Vols", "cherche", options.pop("au_rapport", None), **options)
        await asyncio.sleep(0.1)
        annonces = []
        while standard.en_attente():
            annonces.append(standard.prendre().texte)
        return taches.etat()[0]["statut"], annonces, journal, taches

    try:
        statut, annonces, journal, _t = await jouer(occupe, {})
        verifier("coupé : le serveur était occupé, il repart et finit", (statut, len(essais), len(annonces)), ("finie", 2, 1))
        verifier("coupé : dans la même session, avec l'ordre de vérifier avant de refaire",
                 (essais[1][1], "vérifie d'abord" in essais[1][0], "{pourquoi}" in essais[1][0]), ("s9", True, False))
        verifier("coupé : le journal le dit", any("repart à" in l for l in journal), True)
        statut, annonces, *_ = await jouer({"leve": CLIConnectionError("coupé"), "session": ""})
        verifier("coupé sans session alors qu'il a déjà agi : jamais rejoué", (statut, len(essais)), ("échec", 1))
        statut, *_ = await jouer({"leve": CLIConnectionError("coupé"), "agit": False}, {})
        verifier("coupé avant d'avoir agi : il recommence avec son brief", (statut, essais), ("finie", [("cherche", None)] * 2))
        muet = {**occupe, "agit": False}
        statut, annonces, *_ = await jouer(muet, muet, muet, muet, muet)
        verifier("une panne qui dure : il s'arrête après REPRISE_ECHEC essais et le dit",
                 (statut, len(essais), "a échoué" in annonces[0]), ("échec", 1 + config.REPRISE_ECHEC, True))
        statut, *_ = await jouer(*[occupe] * 30)
        verifier("des pannes sans fin, même en avançant : borné", (statut, len(essais)), ("échec", 1 + 3 * config.REPRISE_ECHEC))
        statut, *_ = await jouer({"erreur": True, "code": 401, "texte": "Invalid credentials"}, {})
        verifier("un refus (401) : réessayer ne sert à rien", (statut, len(essais)), ("échec", 1))
        statut, *_ = await jouer({"leve": RuntimeError("boum")}, {})
        verifier("un vrai bug n'est pas rejoué", (statut, len(essais)), ("échec", 1))
        statut, annonces, *_ = await jouer(occupe, {}, au_rapport=lambda t: t, lecture_seule=True)
        verifier("sa ronde ne réessaie pas et ne dit rien", (statut, len(essais), annonces), ("échec", 1, []))

        fond.fin_de_limite = lambda phrase, maintenant: maintenant
        statut, annonces, *_ = await jouer(limite, {})
        verifier("abonnement épuisé : ce n'est pas un compte rendu, il repart quand il se libère",
                 (statut, len(essais), len(annonces), "tout est fait" in annonces[0]), ("finie", 2, 1, True))
        fond.fin_de_limite = lambda phrase, maintenant: maintenant + timedelta(hours=1)
        statut, annonces, _j, taches = await jouer(limite, {})
        verifier("en attendant : toujours en cours, et il dit pourquoi",
                 (statut, "attend que ton abonnement se libère" in taches.etat()[0]["action"], annonces), ("en cours", True, []))
        taches.annuler(1)
        await asyncio.sleep(0.05)
        verifier("on peut l'annuler pendant qu'il attend", (taches.etat()[0]["statut"], len(essais)), ("annulée", 1))
        fond.fin_de_limite = lambda phrase, maintenant: maintenant + timedelta(days=3)
        statut, annonces, *_ = await jouer(limite, {})
        verifier("libre dans trois jours : il n'attend pas, il te le dit en français",
                 (statut, len(essais), "limite de ton abonnement" in annonces[0]), ("échec", 1, True))

        fond.fin_de_limite = vrais[2]
        midi = datetime(2026, 12, 25, 12, 0)
        verifier("heure de reprise : celle de l'avis, une minute après",
                 fond.fin_de_limite(limite["texte"], midi), datetime(2026, 12, 25, 19, 31))
        verifier("heure de reprise inconnue : une demi-heure", fond.fin_de_limite("limite", midi), datetime(2026, 12, 25, 12, 31))
        verifier("abonnement : rien de noté, il en reste", compteur.epuise_jusqu_a(), None)
        libre = time.time() + 600
        compteur.LIMITES.write_text(fond.json.dumps({"fenetres": {
            "five_hour": {"status": "rejected", "resets_at": libre}, "seven_day": {"status": "allowed", "resets_at": libre + 9999}}}))
        verifier("abonnement épuisé : jusqu'à la fin de la fenêtre pleine", compteur.epuise_jusqu_a(), libre)
        verifier("… et plus après", compteur.epuise_jusqu_a(libre + 1), None)
        compteur.LIMITES.unlink()

        def limite_vue(utilise, statut="allowed_warning", en_plus=False):
            return RateLimitInfo(status=statut, rate_limit_type="five_hour", utilization=utilise, resets_at=int(libre),
                                 raw={"isUsingOverage": en_plus})
        avis = RateLimitEvent(limite_vue(0.82, en_plus=True), "u", "s")
        statut, annonces, *_ = await jouer({"avis": avis})
        verifier("limite apprise par un agent : il ne te coupe pas", (statut, len(annonces)), ("finie", 1))
        compteur.noter_limite(limite_vue(0.83, en_plus=True), en_fond=True)   # un autre agent, juste après
        dites = compteur.alertes_en_attente()
        verifier("… l'alerte et l'usage payant attendent ta prochaine demande",
                 (len(dites), "82 %" in dites[0], "payant" in dites[1]), (2, True, True))
        verifier("… et ne sont dits qu'une fois",
                 (compteur.alertes_en_attente(), compteur.noter_limite(limite_vue(0.84, en_plus=True))), ([], []))
        compteur.noter_limite(limite_vue(1.0, "rejected"), en_fond=True)
        verifier("limite atteinte chez un agent : gardée pour quand Steve la rencontre",
                 (compteur.alertes_en_attente(), len(compteur.noter_limite(limite_vue(1.0, "rejected"))),
                  compteur.noter_limite(limite_vue(1.0, "rejected"))), ([], 1, []))

        for passe in (False, True):   # un agent, puis une passe de boucle
            taches = fond.Taches(fond.Standard(), lambda *_: None)
            tache = fond.Tache(1, "Vols", datetime.now(), boucle=passe)
            garde = _vraies_options(taches, tache).can_use_tool
            dedans = garde.nouvel_essai.__self__   # le Gardien, nu ou dans celui de la boucle
            dedans.a_lu_dehors()
            dedans._reponses.update({"envoyer": True, "effacer": False})
            tache.session = "s9"
            repris = _vraies_options(taches, tache)
            verifier(f"… tes oui d'avant la coupure ne valent plus, tes refus et sa méfiance si (boucle : {passe})",
                     (dedans._reponses, dedans.contenu_externe, dedans.dehors_dans_le_fil), ({"effacer": False}, True, True))
            verifier(f"reparti tout seul : le même gardien, avec sa méfiance (boucle : {passe})",
                     (repris.can_use_tool is garde, repris.resume), (True, "s9"))
        for session in ("", "s9"):
            tache = fond.Tache(1, "Vols", datetime.now(), session=session)
            verifier(f"après un redémarrage de Steve, il a déjà lu dehors (session : {session or 'neuve'})",
                     _vraies_options(taches, tache).can_use_tool.dehors_dans_le_fil, bool(session))
        tache = fond.Tache(1, "Vols", datetime.now(), session="s9", boucle=True)
        verifier("… une passe de boucle aussi",
                 _vraies_options(taches, tache).can_use_tool.a_lu_dehors.__self__.dehors_dans_le_fil, True)
    finally:
        (fond.ClaudeSDKClient, fond.PAUSES_S, fond.fin_de_limite, compteur.LIMITES, fond.Taches._options,
         fond.Taches._patienter) = vrais


async def modeles() -> None:
    """Opus 5.6 pour les vidéos et le travail complexe, Sonnet 5.6 pour tout le reste."""
    import json
    from datetime import datetime
    verifier("modèles : les noms courts valent la version 5.6, un nom complet passe tel quel",
             [config.modele(n) for n in ("sonnet", " Opus ", "haiku", "claude-opus-5-5")],
             ["claude-sonnet-5-6", "claude-opus-5-6", "haiku", "claude-opus-5-5"])
    verifier("modèles : tout le quotidien est sur Sonnet",
             {config.modele(m) for m in (config.MODELE_CLAUDE, config.MODELE_MEMOIRE, config.MODELE_GRAPHE,
                                         config.MODELE_INITIATIVE, config.MODELE_REPONSES, config.MODELE_AGENT_SIMPLE)},
             {"claude-sonnet-5-6"})
    lus: list[str] = []
    taches = fond.Taches(fond.Standard(), lambda *_: None)

    def modele_de(titre: str, brief: str = "x", **k) -> str:
        return _vraies_options(taches, fond.Tache(1, titre, datetime.now(), brief=brief, **k)).model

    verifier("modèles : un agent part chez Opus", modele_de("Comparer des vols"), "claude-opus-5-6")
    verifier("effort : bas quand il te parle, moyen pour ses agents",
             (config.EFFORT, _vraies_options(taches, fond.Tache(1, "Reel", datetime.now())).effort), ("low", "medium"))
    verifier("modèles : une tâche simple chez Sonnet", modele_de("Prix du train", simple=True), "claude-sonnet-5-6")
    verifier("modèles : une vidéo reste chez Opus, même dite simple",
             [modele_de(t, b, simple=True) for t, b in (("Monter le reel", "x"), ("Script", "écris la VIDÉO"))],
             ["claude-opus-5-6"] * 2)
    verifier("modèles : une passe de boucle chez Opus", modele_de("Boucle", boucle=True), "claude-opus-5-6")
    verifier("modèles : sa ronde chez Sonnet", modele_de("Ronde", lecture_seule=True), "claude-sonnet-5-6")

    async def travailler(tache, _brief) -> None:   # rien ne part chez Claude : on regarde seulement ce qui est lancé
        lus.append(tache.modele)
        await asyncio.sleep(3600)

    def neuves() -> fond.Taches:
        t = fond.Taches(fond.Standard(), lambda *_: None)
        t._travailler = travailler
        return t

    t = neuves()
    lancer = next(o for o in fond.outils_fond(t, fond.Programmateur(fond.Standard(), lambda *_: None, t)) if o.name == "lancer_tache_de_fond")
    await lancer.handler({"titre": "Prix du train", "brief": "Lyon", "simple": True})
    await lancer.handler({"titre": "Comparer", "brief": "trois offres"})
    await asyncio.sleep(0)
    verifier("modèles : l'outil transmet « simple »", lus, ["claude-sonnet-5-6", "claude-opus-5-6"])
    verifier("modèles : noté pour la reprise",
             [x["simple"] for x in json.loads(fond.TACHES_VIVANTES.read_text(encoding="utf-8"))], [True, False])
    await t.arreter()
    lus.clear()
    t, avant = neuves(), config.REPRISE_TACHES
    config.REPRISE_TACHES = "oui"
    t.reprendre()
    config.REPRISE_TACHES = avant
    await asyncio.sleep(0)
    verifier("modèles : repris après un redémarrage, chacun garde le sien", lus, ["claude-sonnet-5-6", "claude-opus-5-6"])
    for n in list(t._taches):
        t.annuler(n)


async def file_d_attente() -> None:
    """Plus d'agents que de places : ceux que tu demandes attendent la leur et partent tout seuls, dans l'ordre."""
    config.TACHES_MAX, config.LOT_MEMOIRE_GO = 2, 2.0
    fond.DUREES = Path(tempfile.mkdtemp()) / "durees.json"
    fond.DUREES.write_text(__import__("json").dumps([{"titre": "x", "recette": "", "secondes": 600, "etapes": 9}] * 5))
    for b in ("f1", "f2", "f3", "f4", "f5"):
        barrieres[b] = asyncio.Event()
    t = fond.Taches(fond.Standard(), lambda *_: None)

    def statuts() -> dict[int, str]:
        return {c["numero"]: c["statut"] for c in t.etat()}

    t.lancer("Un", "f1")
    t.lancer("Deux", "f2")
    reponse = t.lancer("Trois", "f3")
    verifier("file : le troisième attend, il n'est pas refusé", (reponse.startswith("Tâche 3 en attente"),
                                                                 "partira toute seule" in reponse), (True, True))
    t.lancer("Quatre", "f4")
    t.lancer("Cinq", "f5")
    await asyncio.sleep(0.05)
    verifier("file : deux travaillent, trois attendent", statuts(),
             {1: "en cours", 2: "en cours", 3: "en attente", 4: "en attente", 5: "en attente"})
    verifier("file : la voix et le menu la disent",
             ("En attente d'une place" in t.lister(), any("attend une place" in e for _n, e in t.entrees_menu())), (True, True))
    verifier("file : pas de temps restant pour qui n'a pas commencé",
             [c["estimation"]["pourcent"] is None for c in t.etat() if c["numero"] in (1, 3)], [False, True])
    verifier("file : une boucle ne passe pas devant (elle compte aussi ceux qui attendent)", t.nombre(), 5)
    gardees = __import__("json").loads(fond.TACHES_VIVANTES.read_text(encoding="utf-8"))
    verifier("file : un redémarrage ne la perd pas", [v["titre"] for v in gardees], ["Un", "Deux", "Trois", "Quatre", "Cinq"])
    t.dire(3, "en français")
    trois = t._trouver(3)
    verifier("file : une précision s'ajoute au brief", trois.brief, "f3\n\nPrécision de l'utilisateur : en français")
    journal: list[str] = []
    t._journal = journal.append
    carte = "4242 4242 4242 4242"
    t.dire(3, f"paie avec {carte}")
    t.dire(1, f"paie avec {carte}")
    verifier("un numéro de carte dans une précision : ni dans le brief, ni sur le disque, ni dans le journal, ni dans le fil",
             [carte in x for x in (trois.brief, fond.TACHES_VIVANTES.read_text(encoding="utf-8"), " ".join(journal),
                                   str(t.fil(1)["evenements"]))], [False] * 4)
    verifier("… mais la précision est bien là", ("paie avec" in trois.brief, len(journal)), (True, 2))
    async def trousseau_muet(_texte: str) -> str:
        raise OSError("pas de Trousseau")
    vrai_proteger, fond.coffre.proteger = fond.coffre.proteger, trousseau_muet
    t._boucle = asyncio.get_running_loop()
    phrase = "connecte-toi, mon mot de passe c'est Xk9!vraiSecret " + "x" * 2000
    await asyncio.to_thread(t.dire_depuis_un_fil, 3, phrase)
    await asyncio.sleep(0.05)
    fond.coffre.proteger = vrai_proteger
    verifier("un mot de passe tapé pour un agent : masqué partout, même si le Trousseau ne répond pas",
             ["vraiSecret" in x for x in (trois.brief, fond.TACHES_VIVANTES.read_text(encoding="utf-8"), " ".join(journal))]
             + ["connecte-toi" in trois.brief], [False, False, False, True])

    async def ranger(texte: str) -> str:
        return texte.replace("Xk9!vraiSecret", "[🔒 mot de passe impots]")
    fond.coffre.proteger = ranger
    await asyncio.to_thread(t.dire_depuis_un_fil, 3, "mon mot de passe impots c'est Xk9!vraiSecret")
    await asyncio.sleep(0.05)
    fond.coffre.proteger = vrai_proteger
    verifier("… et rangé dans le coffre : l'agent en reçoit le nom", "[🔒 mot de passe impots]" in trois.brief, True)
    trois.brief = "f3"   # le faux client reconnaît l'agent à son brief exact
    verifier("file : on peut annuler celui qui attend", (t.annuler(4), statuts()[4], statuts()[3]),
             ("Tâche « Quatre » annulée.", "annulée", "en attente"))
    barrieres["f1"].set()
    await asyncio.sleep(0.05)
    verifier("file : une place se libère, le plus ancien part", (statuts()[3], statuts()[5]), ("en cours", "en attente"))
    verifier("file : « tout arrêter » la vide sans faire partir personne", await asyncio.to_thread(t.annuler_tout_depuis_un_fil), 3)
    await asyncio.sleep(0.05)
    verifier("file : … plus rien ne tourne ni n'attend", (t.nombre(), statuts()[5]), (0, "annulée"))

    # La mémoire du Mac retient les suivants, jamais le premier ; elle revient, ils partent.
    config.TACHES_MAX = 10
    fond.lot.memoire_libre_go = lambda: 1.0
    t = fond.Taches(fond.Standard(), lambda *_: None)
    barrieres["m1"], barrieres["m2"] = asyncio.Event(), asyncio.Event()
    verifier("mémoire basse : le premier part quand même", t.lancer("Un", "m1").startswith("Tâche 1 lancée"), True)
    verifier("mémoire basse : le suivant attend", "assez de mémoire" in t.lancer("Deux", "m2"), True)
    verifier("mémoire toujours basse : il attend encore", (t.avancer(), t.nombre()), (0, 2))
    fond.lot.memoire_libre_go = lambda: 16.0
    verifier("la mémoire revient : il part", (t.avancer(), statuts()), (1, {1: "en cours", 2: "en cours"}))
    fond.lot.memoire_libre_go = lambda: 2.5   # assez pour l'instant, mais les deux derniers n'ont pas encore pris la leur
    verifier("la mémoire que les tout nouveaux vont prendre est comptée", "assez de mémoire" in t.lancer("Trois", "m1"), True)
    fond.lot.memoire_libre_go = lambda: 16.0
    config.TACHES_MAX = 2
    for i in range(fond.FILE_MAX - 1):
        t.lancer(f"Attente {i}", "m1")
    verifier("la file est bornée", t.lancer("De trop", "m1").startswith("Déjà 2 tâches"), True)
    t._extinction = True
    verifier("Steve s'éteint : personne ne part", t.avancer(), 0)
    t._extinction = False
    t.annuler_tout_depuis_un_fil()
    await asyncio.sleep(0.1)


asyncio.run(main())
asyncio.run(agents_coupes())
asyncio.run(file_d_attente())
asyncio.run(modeles())
reprise_apres_redemarrage()
print(f"\n{'✅' if not echecs else '❌'} fond : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
