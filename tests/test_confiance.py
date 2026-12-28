"""Sa confiance et son journal d'audit : ce qu'il fait seul est compté par genre et noté ; ce que tu lui reprends, il le
prépare au lieu de le faire.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_confiance.py

Sans Claude ni réseau : l'état vit dans un dossier temporaire.
"""

import asyncio
import json
import os
import tempfile
import threading
from datetime import datetime, timedelta
from pathlib import Path

threading.Timer(30, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from claude_agent_sdk.types import PermissionResultAllow, PermissionResultDeny  # noqa: E402

from jervis import boucle, confiance, config, permissions  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


TEMP = Path(tempfile.mkdtemp())
confiance.FICHIER, confiance.AUDIT = TEMP / "confiance.json", TEMP / "audit.jsonl"
T0 = datetime(2026, 12, 3, 10, 0)


def remettre_a_zero() -> None:
    confiance.FICHIER.unlink(missing_ok=True)
    confiance.AUDIT.unlink(missing_ok=True)


def lignes_audit() -> list[dict]:
    try:
        return [json.loads(x) for x in confiance.AUDIT.read_text(encoding="utf-8").splitlines()]
    except OSError:
        return []


# --- 1. Le genre d'une action --------------------------------------------------------------------------------------
for outil, entree, attendu in [
    ("mcp__claude_ai_Gmail__send_message", {}, "envoyer"),
    ("mcp__claude_ai_Gmail__reply", {}, "envoyer"),
    ("mcp__jervis__envoyer_whatsapp", {}, "envoyer"),
    ("mcp__social__publish_post", {}, "publier"),
    ("mcp__social__tweet", {}, "publier"),
    ("mcp__jervis__creer_mot_de_passe", {}, "inscrire"),
    ("mcp__jervis__chercher_code_recu", {}, "inscrire"),
    ("Bash", {"command": "git push origin main"}, "code"),
    ("Bash", {"command": "git  push"}, "code"),
    ("Bash", {"command": "git status"}, "formulaire"),
    ("mcp__claude-in-chrome__form_input", {}, "formulaire"),
    ("mcp__claude-in-chrome__computer", {"action": "left_click"}, "formulaire"),
]:
    verifier(f"genre : {outil} {entree.get('command', '')}".strip(), confiance.genre(outil, entree), attendu)
verifier("les cinq genres ont un nom lisible", sorted(confiance.GENRES), ["code", "envoyer", "formulaire", "inscrire", "publier"])

# --- 2. Compter, noter, plafonner ----------------------------------------------------------------------------------
remettre_a_zero()
verifier("au départ, il peut tout faire seul", [confiance.autoriser(g, T0) for g in confiance.GENRES], [None] * 5)
confiance.noter("envoyer", "mcp__claude_ai_Gmail__send_message", "Je t'envoie  un mail\nà Lea", "Lot 3 : Notion", T0)
confiance.noter("envoyer", "mcp__claude_ai_Gmail__reply", "Je réponds", "", T0 + timedelta(minutes=1))
journal = lignes_audit()
verifier("le journal a une ligne par action", len(journal), 2)
verifier("… avec le genre, l'outil (sans préfixe), qui et quoi (sur une ligne)",
         (journal[0]["genre"], journal[0]["outil"], journal[0]["qui"], journal[0]["quoi"]),
         ("envoyer", "send_message", "Lot 3 : Notion", "Je t'envoie un mail à Lea"))
verifier("… et l'heure", journal[0]["quand"], "2026-12-03T10:00:00")
verifier("le compteur du jour monte, les autres genres ne bougent pas",
         (confiance.du_jour(T0), confiance.du_jour(T0 + timedelta(days=1))), ({"envoyer": 2}, {}))
confiance.noter("envoyer", "x", "y", "", T0)
verifier("le journal ne se réécrit pas : on n'y ajoute que", len(lignes_audit()), 3)
avant = config.CONFIANCE_PLAFOND_JOUR
config.CONFIANCE_PLAFOND_JOUR = 3
verifier("le plafond du jour atteint : refus, avec la raison",
         "plafond du jour" in (confiance.autoriser("envoyer", T0) or ""), True)
verifier("… les autres genres restent libres", confiance.autoriser("publier", T0), None)
verifier("… et demain, c'est reparti", confiance.autoriser("envoyer", T0 + timedelta(days=1)), None)
config.CONFIANCE_PLAFOND_JOUR = avant

# --- 3. Le reprendre, le rendre ------------------------------------------------------------------------------------
remettre_a_zero()
r = confiance.corriger("envoyer", "il a écrit à la mauvaise personne", T0)
verifier("corriger : il le dit et promet de préparer", ("ne vais plus envoyer un message ou un mail sans toi" in r,
                                                          "Je prépare" in r), (True, True))
verifier("envoyer est suspendu, avec le motif donné à l'agent",
         "Ne cherche pas un autre moyen" in (confiance.autoriser("envoyer", T0 + timedelta(hours=1)) or ""), True)
verifier("les autres genres ne bougent pas", [confiance.autoriser(g, T0) for g in ("publier", "code")], [None, None])
verifier("après CONFIANCE_REPRISE_H, il retrouve la main",
         confiance.autoriser("envoyer", T0 + timedelta(hours=config.CONFIANCE_REPRISE_H + 1)), None)
verifier("la correction est au journal, avec la raison",
         [(x["genre"], x["outil"], x["qui"], x["quoi"]) for x in lignes_audit()],
         [("envoyer", "correction", "toi", "il a écrit à la mauvaise personne")])
verifier("genre inconnu : refusé", confiance.corriger("virement", "", T0).startswith("Refusé"), True)
avant = config.CONFIANCE_REPRISE_H
config.CONFIANCE_REPRISE_H = 0
confiance.corriger("publier", "", T0)
verifier("REPRISE_H=0 : jusqu'à ce que tu le lui rendes (dans un an, toujours refusé)",
         confiance.autoriser("publier", T0 + timedelta(days=365)) is not None, True)
config.CONFIANCE_REPRISE_H = avant
verifier("redonner : il peut de nouveau", (confiance.redonner("publier", T0).startswith("C'est noté"),
                                           confiance.autoriser("publier", T0)), (True, None))
verifier("… et c'est au journal", lignes_audit()[-1]["outil"], "confiance")
verifier("redonner un genre inconnu : refusé", confiance.redonner("virement").startswith("Refusé"), True)
verifier("l'état dit ce qui est avec toi seulement", "envoyer un message ou un mail : avec toi seulement"
         in confiance.etat(T0 + timedelta(hours=1)), True)
verifier("un fichier abîmé ne casse rien (tout redevient autonome)",
         (confiance.FICHIER.write_text("{pas du json", encoding="utf-8"), confiance.autoriser("envoyer", T0))[1], None)

# --- 4. Le briefing du matin ---------------------------------------------------------------------------------------
remettre_a_zero()
verifier("rien fait : rien à dire", confiance.pour_briefing(T0), "")
confiance.noter("publier", "mcp__social__publish_post", "Je publie", "", T0 - timedelta(hours=5))
confiance.noter("publier", "mcp__social__publish_post", "Je publie", "", T0 - timedelta(hours=4))
confiance.noter("inscrire", "creer_mot_de_passe", "Je crée", "", T0 - timedelta(days=3))
confiance.corriger("code", "non", T0 - timedelta(hours=2))
b = confiance.pour_briefing(T0)
verifier("le briefing compte les dernières 24 h, par genre (pas les corrections, pas les vieilles actions)",
         ("publier 2 fois" in b, "s'inscrire" in b, "pousser du code" in b, "jamais un ordre" in b), (True, False, False, True))

# --- 5. Le gardien d'une passe compte et refuse --------------------------------------------------------------------
async def gardien() -> None:
    remettre_a_zero()
    config.BOUCLE_LIBRE = True
    garde = boucle.gardien("Lot 1 : Notion")
    r = await garde("mcp__claude_ai_Gmail__send_message", {"to": "a@b.fr", "body": "bonjour"}, None)
    verifier("libre : envoyer passe", isinstance(r, PermissionResultAllow), True)
    verifier("… et il est compté et noté, avec la tâche qui l'a fait",
             ([(x["genre"], x["qui"]) for x in lignes_audit()], confiance.du_jour()),
             ([("envoyer", "Lot 1 : Notion")], {"envoyer": 1}))
    await garde("WebSearch", {"query": "annuaires"}, None)
    await garde("Read", {"file_path": "/tmp/x"}, None)
    verifier("lire et chercher ne sont pas comptés (ils ne vont pas plus loin que préparer)", len(lignes_audit()), 1)
    r = await garde("mcp__jervis__alimentation", {"action": "eteindre"}, None)
    verifier("un refus n'est pas compté", (isinstance(r, PermissionResultDeny), len(lignes_audit())), (True, 1))
    confiance.corriger("envoyer", "stop", datetime.now())
    r = await garde("mcp__claude_ai_Gmail__send_message", {"to": "a@b.fr", "body": "re"}, None)
    verifier("repris : l'envoi est refusé, et le refus dit de préparer",
             (isinstance(r, PermissionResultDeny), "Ne cherche pas un autre moyen" in getattr(r, "message", "")),
             (True, True))
    r = await garde("mcp__social__publish_post", {"texte": "Oko est là"}, None)
    verifier("… mais publier, qu'il ne lui a pas repris, passe", isinstance(r, PermissionResultAllow), True)
    r = await garde("mcp__jervis__redonner_confiance", {"genre": "envoyer"}, None)
    verifier("un agent ne se rend pas la main tout seul", isinstance(r, PermissionResultDeny), True)
    for outil in ("mcp__jervis__lancer_lot", "mcp__jervis__lancer_concours"):
        r = await garde(outil, {"objectif": "x", "instruction": "y", "elements": ["a"]}, None)
        verifier(f"un agent ne lance pas d'autres agents : {outil.split('__')[-1]}", isinstance(r, PermissionResultDeny), True)
    config.BOUCLE_LIBRE = False
    r = await boucle.gardien()("mcp__claude_ai_Gmail__send_message", {"to": "a@b.fr"}, None)
    verifier("pas en mode libre : l'envoi reste refusé (la passe prépare)", isinstance(r, PermissionResultDeny), True)

asyncio.run(gardien())

# --- 6. Les outils de Steve ----------------------------------------------------------------------------------------
async def outils() -> None:
    remettre_a_zero()
    o = {t.name: t for t in confiance.outils_confiance()}
    verifier("trois outils", sorted(o), ["autonomie", "corriger_autonomie", "redonner_confiance"])
    r = await o["corriger_autonomie"].handler({"genre": " Envoyer ", "raison": "mauvais destinataire"})
    verifier("corriger_autonomie : accepte la casse et les espaces", ("ne vais plus envoyer" in r["content"][0]["text"],
                                                                      r.get("is_error")), (True, None))
    r = await o["corriger_autonomie"].handler({"genre": "virement", "raison": ""})
    verifier("… un genre inconnu est une erreur", r.get("is_error"), True)
    texte = (await o["autonomie"].handler({}))["content"][0]["text"]
    verifier("autonomie : l'état, les dernières actions et où est le journal",
             ("envoyer un message ou un mail : avec toi seulement" in texte, "correction" in texte, "audit.jsonl" in texte),
             (True, True, True))
    r = await o["redonner_confiance"].handler({"genre": "envoyer"})
    verifier("redonner_confiance", ("de nouveau" in r["content"][0]["text"], confiance.autoriser("envoyer")), (True, None))

asyncio.run(outils())

# --- 7. Dans la cage de Steve --------------------------------------------------------------------------------------
verifier("son journal et sa confiance sont protégés (jamais écrits par un agent)",
         (any("audit.jsonl" in f for f in permissions._STEVE_FICHIERS),
          any("confiance.json" in f for f in permissions._STEVE_FICHIERS),
          permissions.vise_approbations(str(config.ESPACE / "audit.jsonl")),
          permissions.vise_approbations(str(config.ESPACE / "confiance.json"))), (True, True, True, True))
verifier("un autre fichier de l'espace ne l'est pas", permissions.vise_approbations(str(config.ESPACE / "notes.md")), False)
verifier("redonner_confiance demande ton accord, et dit quoi",
         "de nouveau « envoyer » tout seul" in permissions.decrire("mcp__jervis__redonner_confiance", {"genre": "envoyer"}), True)

# --- Réserver : contrôle et décompte d'un seul geste ---------------------------------------------------------------
remettre_a_zero()
plafond0, config.CONFIANCE_PLAFOND_JOUR = config.CONFIANCE_PLAFOND_JOUR, 3
pris = [confiance.reserver("envoyer", T0) for _ in range(10)]
verifier("réserver : au plafond de 3, seules trois places sont prises sur dix demandes", pris.count(None), 3)
verifier("… les autres reçoivent la raison", all("plafond du jour" in p for p in pris if p), True)
confiance.rendre("envoyer")
verifier("rendre : une place revient", (confiance.reserver("envoyer", T0), confiance.reserver("envoyer", T0) is None), (None, False))
config.CONFIANCE_PLAFOND_JOUR = plafond0
remettre_a_zero()
confiance.rendre("publier")
verifier("rendre sans rien de réservé : jamais sous zéro", confiance._lire()["publier"]["aujourdhui"], 0)
confiance.reserver("envoyer", T0)
verifier("journaliser n'ajoute qu'une ligne, sans recompter",
         (confiance.journaliser("envoyer", "x__send", "Je t'envoie un mail", "tâche", T0), len(lignes_audit()),
          confiance._lire()["envoyer"]["aujourdhui"])[1:], (1, 1))
remettre_a_zero()
confiance.corriger("envoyer", "", T0)
verifier("une action sans genre à elle (un clic) est refusée si envoyer est repris",
         "ne plus envoyer" in (confiance.reserver("formulaire", T0 + timedelta(minutes=1), large=True) or ""), True)
verifier("… alors qu'un formulaire connu comme tel (non large) passe", confiance.reserver("formulaire", T0 + timedelta(minutes=1)), None)
verifier("… et pousser du code n'est pas touché par ce reproche-là",
         confiance.reserver("code", T0 + timedelta(minutes=1)), None)
verifier("un geste de page : reconnu par son nom d'outil",
         [confiance.geste_de_page(o) for o in ("mcp__navigateur__browser_click", "mcp__claude-in-chrome__form_input",
                                               "mcp__mac__type_text", "WebSearch", "mcp__navigateur__browser_snapshot")],
         [True, True, True, False, False])
verifier("… un outil de page qu'on ne connaît pas l'est aussi (refus par défaut), pas ce qui ne fait que regarder",
         [confiance.geste_de_page(o) for o in ("mcp__claude-in-chrome__computer", "mcp__claude-in-chrome__javascript_tool",
                                               "mcp__playwright__browser_evaluate", "mcp__playwright__browser_navigate",
                                               "mcp__mac__ouvrir_app", "mcp__claude-in-chrome__read_page",
                                               "mcp__playwright__browser_take_screenshot", "mcp__jervis__demander_accord",
                                               "mcp__claude_ai_Gmail__create_draft", "Bash")],
         [True, True, True, True, True, False, False, False, False, False])
verifier("reprise_en_cours : envoyer repris → les gestes de page sont refusés",
         "un clic ou un champ" in (confiance.reprise_en_cours(T0 + timedelta(minutes=1)) or ""), True)
verifier("… et plus rien de repris, plus de refus", (confiance.redonner("envoyer"), confiance.reprise_en_cours(T0))[1], None)
confiance.corriger("envoyer", "", T0)
verifier("le refus ne prend aucune place", confiance._lire()["envoyer"]["aujourdhui"], 0)
remettre_a_zero()
verifier("lots.json est un registre que seul le code écrit", permissions.vise_approbations(str(config.ESPACE / "lots.json")), True)
verifier("… et la cage le ferme aussi", "espace/lots.json" in permissions._STEVE_FICHIERS, True)

verifier("agents_finis.jsonl aussi : un brief glissé là repartirait avec relancer_agent",
         (permissions.vise_approbations(str(config.ESPACE / "agents_finis.jsonl")),
          "espace/agents_finis.jsonl" in permissions._STEVE_FICHIERS), (True, True))

print(f"{'✅' if not echecs else '❌'} confiance : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
