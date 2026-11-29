"""La sauvegarde de tes réglages dans un dépôt GitHub privé : ce qui part, ce qui reste sur le Mac.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_sauvegarde.py

Rien ne sort du Mac : un faux Steve dans un dossier temporaire, et gh et git remplacés par des faux.
"""

import os
import tempfile
import threading
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import sauvegarde  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


TMP = Path(tempfile.mkdtemp(prefix="jervis-sauvegarde-"))
STEVE, CIBLE = TMP / "Jervis", TMP / "clone"
for chemin, contenu in {
    "reglages.json": '{"LANGUES": "fr"}',
    "memoire.md": "- son IBAN : FR76 3000 6000 0112 3456 7890 189\n- il aime le thé\n",
    "mcp.json": '{"serveurs": {"x": {"env": {"API_KEY": "sk-ant-api03-abcdefghijklmnop"}}}}',
    "lecons.md": "- Resend : la clé commence par re_ (jamais écrite ici)\n",
    "espace/savoir-faire/telecharger-releves.md": "1. ouvrir le site\n",
    "espace/telephones.json": '{"maman": "+33600000000"}',
    "espace/conversations.jsonl": '{"dit": "bonjour"}\n',
    "navigateur/Default/Cookies": "cookies",
    "documents/carte-identite.pdf": "%PDF",
    "jervis.log": "journal",
}.items():
    (STEVE / chemin).parent.mkdir(parents=True, exist_ok=True)
    (STEVE / chemin).write_text(contenu)
(STEVE / "voix.npy").write_bytes(bytes(range(256)))
(STEVE / "modeles" / "voix").mkdir(parents=True)
(STEVE / "modeles" / "voix" / "hey_steve.onnx").write_bytes(b"onnx")
(STEVE / "modeles" / "voix" / "gtcrn_simple.onnx").write_bytes(b"lourd")
AGENT = TMP / "local.jervis.assistant.plist"
AGENT.write_text("<plist><dict><key>Label</key><string>local.jervis.assistant</string></dict></plist>")

CIBLE.mkdir()
(CIBLE / ".git").mkdir()
(CIBLE / ".git" / "HEAD").write_text("ref: refs/heads/main")
(CIBLE / "vieux.md").write_text("retiré depuis")

gardes, ecartes = sauvegarde.preparer(CIBLE, STEVE, AGENT)
dans = sorted(p.relative_to(CIBLE).as_posix() for p in CIBLE.rglob("*") if p.is_file() and ".git" not in p.parts)
verifier("ce qui part", dans, sorted([
    "LISEZMOI.md", "LaunchAgents/local.jervis.assistant.plist", "espace/savoir-faire/telecharger-releves.md",
    "lecons.md", "memoire.md", "modeles/voix/hey_steve.onnx", "reglages.json", "voix.npy"]))
verifier("jamais : cookies, documents, conversations, téléphones, journal, modèles qui se retéléchargent",
         [x for x in dans if any(m in x for m in ("navigateur", "documents", "conversations", "telephones",
                                                   "jervis.log", "gtcrn"))], [])
verifier("une clé d'API dedans → le fichier reste sur le Mac, et on le dit",
         ("mcp.json" in dans, any("mcp.json" in e and "clé d'API" in e for e in ecartes)), (False, True))
verifier("l'IBAN est masqué, le reste intact", (CIBLE / "memoire.md").read_text(),
         "- son IBAN : [🔒 un IBAN]\n- il aime le thé\n")
verifier("un « re_ » tout court n'est pas une clé", "lecons.md" in dans, True)
verifier("la voix est copiée à l'octet près", (CIBLE / "voix.npy").read_bytes(), bytes(range(256)))
verifier("le .git est gardé, l'ancien fichier retiré", ((CIBLE / ".git" / "HEAD").exists(), (CIBLE / "vieux.md").exists()),
         (True, False))
verifier("la liste rendue = ce qui est écrit (sans le LISEZMOI)", sorted(gardes + ["LISEZMOI.md"]), dans)

# --- Jamais dans un dépôt public ------------------------------------------------------------------------------------
appels: list[tuple] = []
reponses = {"view": (0, '{"isPrivate": false}')}


def faux_lancer(*cmd, dossier=None):
    appels.append(cmd)
    return reponses.get(cmd[2] if cmd[0] == "gh" else cmd[1], (0, ""))


sauvegarde._lancer = faux_lancer
verifier("dépôt public → rien n'est envoyé", (sauvegarde.sauvegarder("moi/jervis-sauvegarde", TMP / "c2"),
                                             [c for c in appels if c[0] == "git" or "clone" in c]), (1, []))
appels.clear()
reponses = {"view": (1, "not found"), "create": (1, "auth")}
verifier("création refusée → arrêt", (sauvegarde.sauvegarder("jervis-sauvegarde", TMP / "c3"),
                                     [c[2] for c in appels if c[0] == "gh"]), (1, ["view", "create"]))
verifier("créé privé, jamais public", any("--private" in c for c in appels) and not any("--public" in c for c in appels),
         True)

print(f"\n{'✅' if not echecs else '❌'} sauvegarde : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
