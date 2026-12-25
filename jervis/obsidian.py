"""Obsidian : la même mémoire, dans tes notes.

Avec JERVIS_OBSIDIAN=/chemin/de/ton/coffre, sa mémoire (memoire.md), son carnet de leçons, son lexique, ses
objectifs et tes habitudes vivent dans le dossier « Steve » de ton coffre Obsidian. Ce sont de simples fichiers Markdown : un seul
exemplaire, lu et écrit par lui comme par toi. Pas de synchronisation, donc rien qui se perde entre deux copies.

Au démarrage, `preparer()` :
- crée le dossier « Steve » du coffre s'il n'existe pas ;
- y COPIE ce qui était dans ~/Jervis (sans rien supprimer là-bas : l'original reste, c'est ta sauvegarde) ;
- si le coffre a déjà un fichier du même nom qui diffère, ne l'écrase JAMAIS : il garde celui du coffre, et met
  l'ancien de côté dans sauvegardes/avant-obsidian/ ;
- écrit une note d'accueil « Steve.md » qui renvoie vers ces fichiers ([[memoire]], [[lecons]]…).

Rien ne sort du Mac. Obsidian lui-même n'est pas nécessaire pour que ça marche : c'est un dossier de notes.
Test : PYTHONPATH=. .venv/bin/python tests/test_obsidian.py
"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from . import config

FICHIERS = ("memoire.md", "lecons.md", "lexique.md", "objectifs.md", "habitudes.md")

FAITS: list[str] = []   # ce que `preparer` a fait au démarrage (affiché une fois par le journal)

ACCUEIL = """# Steve

La mémoire de Steve, la même que celle qu'il utilise quand il te parle. Corrige-la ici : il la relit à la
conversation suivante.

- [[memoire]] : ce qu'il sait de toi (une ligne par fait, rangée par rubrique ; « Ce qui n'est plus vrai » garde
  l'historique de ce qui a changé)
- [[lecons]] : ce qu'il a appris sur sa façon de travailler
- [[lexique]] : les mots que la reconnaissance vocale écorche chez toi
- [[objectifs]] : les chantiers que tu lui as confiés
- [[habitudes]] : ce que tu lui demandes souvent (il le remarque tout seul)
- le dossier « videos » : une note par vidéo retenue (ce qu'il faut en garder, le code à l'écran, la transcription)

Pour qu'il oublie quelque chose : supprime la ligne. Pour qu'il le retienne : ajoute une ligne « - … ».
Ne mets ni mot de passe ni numéro de carte ici : ils vont dans son coffre, pas dans une note.
"""


def preparer(source: Path | None = None, cible: Path | None = None, sauvegardes: Path | None = None) -> list[str]:
    """Met le coffre en place. Rend ce qui a été fait (une phrase par chose), vide si Obsidian n'est pas branché
    ou si tout était déjà prêt. N'échoue jamais : une erreur est rendue comme une phrase, jamais levée."""
    source = source or config.DOSSIER
    cible = cible or config.DOSSIER_MEMOIRE
    if cible == source:  # JERVIS_OBSIDIAN vide : les fichiers restent chez lui
        return []
    faits: list[str] = []
    try:
        cible.mkdir(parents=True, exist_ok=True)
        for nom in FICHIERS:
            ici, la = source / nom, cible / nom
            if not ici.is_file():
                continue
            if not la.exists():
                shutil.copy2(ici, la)
                faits.append(f"{nom} copié dans Obsidian")
            elif la.read_bytes() != ici.read_bytes() and not _deja_mis_de_cote(ici, sauvegardes):
                _mettre_de_cote(ici, sauvegardes)
                faits.append(f"{nom} : le coffre en avait déjà un (gardé tel quel) ; l'ancien est dans sauvegardes/")
        if not (cible / "Steve.md").exists():
            (cible / "Steve.md").write_text(ACCUEIL, encoding="utf-8")
            faits.append("note d'accueil Steve.md créée")
    except OSError as e:
        faits.append(f"Obsidian n'a pas pu être préparé ({e.__class__.__name__} : {str(e)[:100]})")
    return faits


def _dossier_cote(sauvegardes: Path | None) -> Path:
    return (sauvegardes or config.DOSSIER / "sauvegardes") / "avant-obsidian"


def _deja_mis_de_cote(fichier: Path, sauvegardes: Path | None) -> bool:
    """Le même contenu a déjà été mis de côté (pour ne pas en refaire une copie à chaque démarrage)."""
    dossier = _dossier_cote(sauvegardes)
    return dossier.is_dir() and any(c.name.endswith(f"-{fichier.name}") and c.read_bytes() == fichier.read_bytes()
                                    for c in dossier.iterdir())


def _mettre_de_cote(fichier: Path, sauvegardes: Path | None) -> None:
    dossier = _dossier_cote(sauvegardes)
    dossier.mkdir(parents=True, exist_ok=True)
    shutil.copy2(fichier, dossier / f"{datetime.now():%Y%m%d-%H%M%S}-{fichier.name}")
