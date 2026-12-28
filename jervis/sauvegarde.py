"""Sauvegarde tes réglages de Steve dans un dépôt GitHub privé, à toi.

    zsh outils/sauvegarder.command      (ou double-clic dessus)

Ce qui part : tes réglages (langues, modes, rangement, autorisations, serveurs MCP), ce qu'il sait de toi
(memoire.md, lecons.md, lexique.md, objectifs.md, habitudes.md), sa voix apprise de la tienne (voix*.npy, ton mot d'éveil
entraîné), ses savoir-faire, ses programmes, la liste de ses comptes et de son coffre (les noms, jamais les
valeurs) et le LaunchAgent qui le lance au démarrage.

Ce qui ne part jamais : les valeurs de ton coffre et tes mots de passe (ils restent dans ton Trousseau), les
cookies de son navigateur, tes documents, vos conversations, son journal, les numéros de téléphone. Chaque
fichier texte passe d'abord par le coffre (un IBAN, un numéro de sécu, une carte, une valeur rangée y deviennent
« [🔒 …] ») ; un fichier où traîne une clé d'API ou un jeton est laissé de côté, et on te dit lequel.

Rien n'est poussé si le dépôt n'est pas privé.
"""

from __future__ import annotations

import asyncio
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import coffre, config

FICHIERS = ["reglages.json", "voix_choisie.txt", "modes.json", "rangement.json", "autorisations.json",
            "alternatives.json", "mcp.json", "memoire.md", "lecons.md", "lexique.md", "objectifs.md", "habitudes.md",
            "initiative.md", "voix.npy", "voix_depart.npy", "voix_centres.npy",
            "espace/coffre.json", "espace/comptes.jsonl", "espace/apis_connues.json", "espace/programmes.json",
            "espace/limites_sites.json", "espace/reels.json"]
MEMOIRES = {"memoire.md", "lecons.md", "lexique.md", "objectifs.md", "habitudes.md"}
DOSSIERS = ["espace/savoir-faire", "espace/outils_fiches"]
MOT_D_EVEIL = "modeles/voix/hey_*"     # ton mot d'éveil entraîné (les autres modèles se retéléchargent)
LAUNCH_AGENT = Path.home() / "Library" / "LaunchAgents" / "local.jervis.assistant.plist"
TEXTES = {".md", ".json", ".jsonl", ".txt", ".plist", ".csv"}
TAILLE_MAX = 50 * 1024 * 1024          # GitHub refuse un fichier de plus de 100 Mo ; au-delà de 50, on le dit
CLONE = config.DOSSIER / "sauvegardes" / "github"   # (sauvegardes/ n'est jamais commité dans le dépôt de Steve)

# Une clé d'API ou un jeton : le fichier entier reste sur le Mac.
_JETON = re.compile(r"sk-ant-[\w-]{10,}|\bsk-[A-Za-z0-9_-]{20,}|\bgh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}"
                    r"|\bAKIA[0-9A-Z]{16}\b|\bxox[abpr]-[\w-]{10,}|\bre_[A-Za-z0-9_]{20,}|\bAIza[\w-]{30,}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY|\bBearer\s+[\w.-]{20,}"
                    r"|[\"']?(?:api[_-]?key|token|secret|password|mot_de_passe)[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}",
                    re.IGNORECASE)

LISEZMOI = f"""# Sauvegarde de {config.PRENOM}

Faite par `zsh outils/sauvegarder.command`. Dépôt **privé** : ne le rends jamais public.

Pour tout remettre sur un Mac neuf, après avoir installé Steve (`installer.command`) :

```zsh
gh repo clone <ce dépôt> /tmp/sauvegarde
rsync -a --exclude .git --exclude LaunchAgents --exclude LISEZMOI.md /tmp/sauvegarde/ ~/Jervis/
cp /tmp/sauvegarde/LaunchAgents/*.plist ~/Library/LaunchAgents/
```

Pas ici, exprès : tes mots de passe et les valeurs de ton coffre (dans ton Trousseau : redonne-les-lui), les
cookies de son navigateur (reconnecte-toi), tes documents, vos conversations, son journal.
"""


def a_sauver(dossier: Path | None = None, agent: Path | None = None) -> list[tuple[Path, str]]:
    """(fichier sur le Mac, chemin dans la sauvegarde), pour ce qui existe."""
    dossier = dossier or config.DOSSIER
    agent = LAUNCH_AGENT if agent is None else agent
    # Avec Obsidian (JERVIS_OBSIDIAN), la mémoire et le carnet sont dans le coffre : c'est cet exemplaire qu'on sauve.
    def ou(f: str) -> Path:
        return (config.DOSSIER_MEMOIRE if dossier == config.DOSSIER and f in MEMOIRES else dossier) / f
    liste = [(ou(f), f) for f in FICHIERS if ou(f).is_file()]
    for d in DOSSIERS:
        liste += [(p, p.relative_to(dossier).as_posix()) for p in sorted((dossier / d).rglob("*"))
                  if p.is_file() and not p.name.startswith(".")]
    liste += [(p, p.relative_to(dossier).as_posix()) for p in sorted(dossier.glob(MOT_D_EVEIL)) if p.is_file()]
    if agent.is_file():
        liste.append((agent, f"LaunchAgents/{agent.name}"))
    return liste


def preparer(cible: Path, dossier: Path | None = None, agent: Path | None = None) -> tuple[list[str], list[str]]:
    """Refait le contenu de `cible` (sauf .git) : (ce qui y est, ce qui est resté sur le Mac et pourquoi)."""
    for p in cible.iterdir():
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    gardes, ecartes = [], []
    for source, chemin in a_sauver(dossier, agent):
        if source.stat().st_size > TAILLE_MAX:
            ecartes.append(f"{chemin} (trop gros pour GitHub)")
            continue
        dest = cible / chemin
        dest.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix.lower() in TEXTES:
            texte = source.read_text(encoding="utf-8", errors="replace")
            if _JETON.search(texte):
                ecartes.append(f"{chemin} (une clé d'API ou un jeton dedans)")
                continue
            dest.write_text(coffre.masquer(texte), encoding="utf-8")
        else:
            shutil.copyfile(source, dest)
        gardes.append(chemin)
    (cible / "LISEZMOI.md").write_text(LISEZMOI, encoding="utf-8")
    return gardes, ecartes


def _lancer(*cmd: str, dossier: Path | None = None) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, cwd=dossier, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return r.returncode, (r.stdout + r.stderr).strip()


def depot_prive(nom: str) -> bool | None:
    """True s'il est privé, False s'il est public, None s'il n'existe pas (ou que GitHub ne répond pas)."""
    code, sortie = _lancer("gh", "repo", "view", nom, "--json", "isPrivate")
    if code:
        return None
    try:
        return bool(json.loads(sortie)["isPrivate"])
    except (ValueError, KeyError):
        return None


def sauvegarder(nom: str | None = None, clone: Path = CLONE) -> int:
    nom = nom or config.SAUVEGARDE_DEPOT
    prive = depot_prive(nom)
    if prive is None:
        code, sortie = _lancer("gh", "repo", "create", nom, "--private",
                               "--description", f"Sauvegarde des réglages de {config.PRENOM} (privé)")
        if code:
            print(f"❌ Je n'ai pas pu créer le dépôt privé « {nom} » : {sortie}\n   (gh auth login, puis relance.)")
            return 1
        prive = depot_prive(nom)
    if prive is not True:
        print(f"❌ Le dépôt « {nom} » est public (ou illisible) : je n'y mets rien. Rends-le privé sur GitHub.")
        return 1
    if not (clone / ".git").is_dir():
        clone.parent.mkdir(parents=True, exist_ok=True)
        code, sortie = _lancer("gh", "repo", "clone", nom, str(clone))
        if code:
            print(f"❌ Impossible de le récupérer : {sortie}")
            return 1
    try:
        asyncio.run(coffre.charger())   # pour masquer aussi les valeurs déjà rangées, mot pour mot
    except Exception:  # noqa: BLE001 (sans Trousseau, les IBAN, numéros de sécu et cartes restent masqués)
        pass
    gardes, ecartes = preparer(clone)
    _lancer("git", "add", "-A", dossier=clone)
    if not _lancer("git", "diff", "--cached", "--quiet", dossier=clone)[0]:
        print(f"✅ Rien de neuf depuis la dernière sauvegarde ({len(gardes)} fichiers).")
        return 0
    code, sortie = _lancer("git", "commit", "-q", "-m", f"Sauvegarde du {time.strftime('%d/%m/%Y à %H:%M')}",
                           dossier=clone)
    if not code:
        code, sortie = _lancer("git", "push", "-q", "origin", "HEAD:main", dossier=clone)
    if code:
        print(f"❌ La sauvegarde n'est pas partie : {sortie}")
        return 1
    print(f"✅ {len(gardes)} fichiers sauvegardés dans ton dépôt privé « {nom} ».")
    for e in ecartes:
        print(f"   ⚠️  Resté sur le Mac : {e}")
    return 0


if __name__ == "__main__":
    sys.exit(sauvegarder(sys.argv[1] if len(sys.argv) > 1 else None))
