"""Il parle dès qu'il agit : la description d'une commande dite à sa place (« Je vais lire le journal. »).
    PYTHONPATH=. .venv/bin/python tests/test_annonce.py
"""

import asyncio
import json
import sys

from claude_agent_sdk import AssistantMessage, StreamEvent, TextBlock, ToolUseBlock

from jervis import brain

rates = 0


def verifier(nom, obtenu, attendu):
    global rates
    ok = obtenu == attendu
    rates += not ok
    print(f"{'✅' if ok else '❌'} {nom}" + ("" if ok else f"\n     obtenu : {obtenu!r}\n     attendu : {attendu!r}"))


# --- 1. La phrase -----------------------------------------------------------------------------------------------------
for description, attendu in [
    ("Lire la fin du journal", "Je vais lire la fin du journal."),
    ("Ouvrir WhatsApp", "Je vais ouvrir WhatsApp."),
    ("Vérifier que la page répond.", "Je vais vérifier que la page répond."),
    ("Voir les rushs d'hier", "Je vais voir les rushs d'hier."),
    ("Se connecter au site", "Je vais me connecter au site."),
    ("S’assurer que le son marche", "Je vais m'assurer que le son marche."),
    ("Écrire les 30 légendes", "Je vais écrire les 30 légendes."),
    ("List files in directory", ""),                       # anglais
    ("Compare files", ""),
    ("Filter the results", ""),
    ("Lire le fichier /Users/moi/secret.txt", ""),         # un chemin
    ("Lancer montage.py", ""),                             # un nom de fichier
    ("Lancer git --force", ""),                            # du code
    ("Lire $HOME", ""),
    ("Chercher 4970 1012 3456 7890", ""),                # un long numéro
    ("Chercher le 06 12 34 56 78", ""),
    ("Ne rien faire", ""),                                 # rien à annoncer
    ("Journal du jour", ""),                               # pas un verbe
    ("Lire " + "un mot et " * 6, ""),                      # trop long
    ("", ""),
    ("Compter ce qui prend 10 Go", "Je vais compter ce qui prend 10 Go."),
    ("Essayer le mot de passe Soleil42", ""),              # un secret que le coffre ne connaît pas
    ("Lire le code 4821", ""),
    ("Chercher le 06, 12, 34, 56, 78", ""),
    ("Tester abcdefabcdefabcdefabcdefabcdef", ""),
    ("Lire le .zshrc", ""),
    ("Titre de la page active", ""),                       # des noms qui ressemblent à des verbes
    ("Dossier des rushs", ""),
    ("Dernier message reçu", ""),
    ("Docker compose restart", ""),
    ("Supprimer le dossier des rushs", ""),                # sera demandé : pas dit deux fois
    ("Arrêter la musique", ""),                            # « arrête » doit rester à toi
    ("Vérifier l'arrêt du serveur", ""),
]:
    verifier(f"« {description[:40]} »", brain._je_vais(description), attendu)

_masquer = brain.coffre.masquer
brain.coffre.masquer = lambda t, **_: t.replace("azertymoi", "[🔒 impots]")
verifier("un secret du coffre n'est jamais dit", brain._je_vais("Essayer azertymoi sur le site"), "")
brain.coffre.masquer = _masquer


# --- 2. Dans le flux d'une réponse ------------------------------------------------------------------------------------
def ev(event):
    return StreamEvent(uuid="u", session_id="s", parent_tool_use_id=None, event=event)


def outil(nom, entree):
    """L'outil tel qu'il arrive : en petits morceaux, puis entier."""
    ecrit = json.dumps(entree)
    return [ev({"type": "content_block_start", "index": 1, "content_block": {"type": "tool_use", "name": nom}}),
            *(ev({"type": "content_block_delta", "index": 1,
                  "delta": {"type": "input_json_delta", "partial_json": ecrit[i:i + 7]}}) for i in range(0, len(ecrit), 7)),
            AssistantMessage(content=[ToolUseBlock("t", nom, entree)], model="m", parent_tool_use_id=None)]


def bash(description, commande="ls"):
    return outil("Bash", {"command": commande, "description": description})


def texte(t):
    return ev({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": t}})


class FauxClaude:
    def __init__(self, flux): self.flux = flux
    async def query(self, *_a, **_k): pass
    async def interrupt(self): pass

    async def receive_response(self):
        for m in self.flux:
            yield m


async def reponse(flux, demande="regarde mes vidéos", ecrit=None):
    dit = []

    async def parler(p): dit.append(p)
    async def confirmer(_q): return True
    c = brain.Cerveau(parler, confirmer, journal=lambda *_: None, anticiper=None, patience=False)
    c._client = FauxClaude(flux)
    await c.demander(demande, ecrit=ecrit)
    return dit, c.agit_en_silence


LIRE = bash("Lire le journal")
RIEN = [texte("RI"), texte("EN"), AssistantMessage(content=[TextBlock("RIEN")], model="m", parent_tool_use_id=None)]
for nom, flux, demande, attendu in [
    ("dite, même en morceaux", LIRE, "regarde", (["Je vais lire le journal."], False)),
    ("une seule fois par réponse", LIRE + bash("Compter les lignes"), "regarde", (["Je vais lire le journal."], False)),
    ("il a déjà parlé : rien de plus", [texte("Je fouille ton journal. "), *LIRE], "regarde", (["Je fouille ton journal."], False)),
    ("la première n'est pas bonne à dire : la suivante l'est", bash("List files") + LIRE, "regarde",
     (["Je vais lire le journal."], True)),
    ("rien de bon à dire : silence, et le chrono le sait", bash("List files"), "regarde", ([], True)),
    ("la description citée dans la commande ne compte pas",
     bash("Lire le journal", 'echo \'{"description": "Tout casser"}\''), "regarde", (["Je vais lire le journal."], False)),
    ("un compte rendu d'agent : il travaille sans rien annoncer", LIRE, "(tâche de fond terminée) Reel : fini", ([], True)),
    ("une reprise après coupure vient de toi", LIRE, "(interrompu) regarde plutôt le journal", (["Je vais lire le journal."], False)),
    ("« continue » vient de toi", LIRE, "(reprends) Il t'a coupé et te demande la suite.", (["Je vais lire le journal."], False)),
    ("après l'annonce, toujours pas de « Bien sûr ! »", [*LIRE, texte("Bien sûr ! Il y a trois erreurs.")], "regarde",
     (["Je vais lire le journal.", "Il y a trois erreurs."], False)),
    ("après l'annonce, rien qu'un « Bien sûr ! » : il confirme", [*LIRE, texte("Bien sûr !")], "regarde",
     (["Je vais lire le journal.", "OK."], False)),
    ("de l'anglais derrière une note en français", LIRE,
     "(Pendant que tu répondais, il a ajouté :) what is in the log of this morning", ([], True)),
    ("un mot court à un agent (muet), puis une commande : elle est dite",
     outil("mcp__jervis__dire_a_un_agent", {"numero": 6, "texte": "Ajoute Lyon."}) + LIRE, "regarde", (["Je vais lire le journal."], True)),
    ("pas pour lui (« RIEN ») : pas un mot", RIEN, "et maintenant la météo", ([], False)),
    ("une commande annoncée, puis « RIEN » : le mot n'est jamais dit", LIRE + RIEN, "regarde",
     (["Je vais lire le journal."], False)),
    ("tu lui parles anglais : pas de « Je vais »", LIRE, "what is in the log of this morning please", ([], True)),
]:
    verifier(nom, asyncio.run(reponse(flux, demande)), attendu)
verifier("par écrit, rien n'est dit", asyncio.run(reponse(LIRE, ecrit=lambda _t: None)), ([], False))

sys.exit(bool(rates))
