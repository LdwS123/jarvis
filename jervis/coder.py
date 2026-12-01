"""L'atelier du tableau de bord (le bouton « Coder ») : ton projet du moment, l'ouvrir dans ton éditeur (Cursor par
défaut), dans un terminal, dans le Finder ou avec Claude Code, sa page GitHub, et les serveurs de dev qui tournent
sur ton Mac (les ouvrir dans le navigateur, les arrêter). Tout se lit sur le Mac (le dernier dossier de Cursor, git,
lsof, ps) : rien ne part ailleurs.

Le projet du moment : celui que tu as choisi dans l'atelier, sinon le dernier dossier ouvert dans Cursor (ou VS
Code), sinon le dépôt que tu as touché le plus récemment (dev.trouver_depots). Ce qui ouvre quelque chose sur l'écran
du Mac ne marche que devant le Mac ; depuis ton téléphone, tu vois l'atelier, tu choisis le projet et tu arrêtes un
serveur.
"""

from __future__ import annotations

import json
import os
import shlex
import signal
import subprocess
import tempfile
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any, Callable

from . import config, dev

PORT_MAX = 49152          # au-delà : les ports éphémères du système, pas des serveurs de dev
PROJETS_MAX = 8           # les puces « Projets récents » de l'atelier
_GITHUB_S = 120           # l'adresse GitHub d'un projet, relue au plus toutes les deux minutes
GARDE_S = 3               # l'atelier, recalculé au plus toutes les trois secondes (la page le redemande)
TERMINAUX = ("iTerm", "Warp", "Terminal")   # le premier installé ouvre tes dossiers (Terminal est toujours là)
_DOSSIERS_APPS = (Path("/Applications"), Path.home() / "Applications", Path("/System/Applications/Utilities"),
                  Path("/System/Applications"))


def _sortie(*commande: str) -> str:
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL,
                              env=dev._env()).stdout
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        return ""


def _lancer(commande: list[str]) -> bool:
    """`open …` : vrai si macOS a pu l'ouvrir."""
    try:
        return subprocess.run(commande, capture_output=True, timeout=10, stdin=subprocess.DEVNULL).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _tuer(pid: int) -> str | None:
    """SIGTERM (il s'arrête proprement) ; rend pourquoi ça n'a pas marché, ou None."""
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        return None  # déjà fini
    except PermissionError:
        return "il n'est pas à toi"
    return None


# Les tests les remplacent : rien ne tourne vraiment, rien ne s'ouvre.
SORTIE: Callable[..., str] = _sortie
LANCER: Callable[[list[str]], bool] = _lancer
TUER: Callable[[int], str | None] = _tuer

_choisi: Path | None = None                      # le projet choisi dans l'atelier (None : il suit Cursor)
_github: dict[Path, tuple[float, str | None]] = {}
_garde: tuple[float, dict[str, Any]] | None = None
_verrou = threading.Lock()  # le sien : chercher tes dépôts peut prendre une seconde, le reste du tableau n'attend pas


# --- Le projet du moment --------------------------------------------------------------------------------------

def _stockages() -> list[Path]:
    base = Path.home() / "Library" / "Application Support"
    return [base / app / "User" / "globalStorage" / "storage.json" for app in ("Cursor", "Code")]


def dossiers_editeur() -> list[Path]:
    """Les dossiers ouverts dans Cursor (puis VS Code), la dernière fenêtre active d'abord."""
    vus: list[Path] = []
    for fichier in _stockages():
        try:
            fenetres = json.loads(fichier.read_text(encoding="utf-8")).get("windowsState") or {}
        except (OSError, ValueError, AttributeError):
            continue
        for fenetre in [fenetres.get("lastActiveWindow"), *(fenetres.get("openedWindows") or [])]:
            uri = fenetre.get("folder") if isinstance(fenetre, dict) else None
            if not isinstance(uri, str) or not uri.startswith("file://"):
                continue  # un espace de travail distant (ssh, conteneur) : rien à ouvrir sur ce Mac
            chemin = Path(urllib.parse.unquote(urllib.parse.urlparse(uri).path))
            if chemin not in vus and chemin.is_dir():
                vus.append(chemin)
    return vus


def projets(n: int = PROJETS_MAX) -> list[Path]:
    """Tes projets récents : les dossiers de Cursor (ramenés à la racine de leur dépôt), puis tes dépôts git du plus
    récemment touché au plus ancien."""
    liste: list[Path] = []
    depots = [d for d in dev.trouver_depots() if not dev.est_worktree(d)]  # un worktree : le même projet, à côté
    for d in [*(dev.racine_depot(c) or c for c in dossiers_editeur()), *depots]:
        if d != Path.home() and d not in liste:
            liste.append(d)
    return liste[:n]


def projet_du_moment() -> Path | None:
    if _choisi is not None and _choisi.is_dir():
        return _choisi
    tous = projets(1)
    return tous[0] if tous else None


def choisir(chemin: str) -> bool:
    """Le projet de l'atelier : un de tes projets récents (rien d'autre), ou « » pour suivre Cursor."""
    global _choisi
    oublier()
    if not chemin:
        _choisi = None
        return True
    trouve = next((p for p in projets(PROJETS_MAX * 3) if str(p) == chemin), None)
    if trouve is None:
        return False
    _choisi = trouve
    return True


# --- Ce qui l'ouvre -------------------------------------------------------------------------------------------

def installee(app: str) -> bool:
    return any((d / f"{app}.app").is_dir() for d in _DOSSIERS_APPS)


def editeur() -> str:
    voulu = " ".join(config.EDITEUR.split())
    return dev.APPS_EDITEUR.get(voulu.casefold(), voulu) or "Cursor"


def terminal() -> str:
    return next((t for t in TERMINAUX if installee(t)), "Terminal")


def claude() -> str | None:
    """Le programme de Claude Code (là où l'installe son script, ou npm, ou Homebrew)."""
    trouve = dev.binaire("claude")
    local = Path.home() / ".claude" / "local" / "claude"
    return trouve or (str(local) if os.access(local, os.X_OK) else None)


def github(depot: Path) -> str | None:
    quand, url = _github.get(depot, (0.0, None))
    if time.monotonic() - quand > _GITHUB_S:
        url = dev.url_github(SORTIE(*dev._git(depot, "remote", "get-url", "origin")))
        _github[depot] = (time.monotonic(), url)
    return url


def _script_claude(depot: Path, programme: str) -> Path:
    """Un fichier .command que Terminal lance tel quel : il va dans le projet et ouvre Claude Code. Pas besoin de
    piloter Terminal (aucune autorisation Automatisation à donner)."""
    fichier = Path(tempfile.gettempdir()) / "steve-claude-code.command"
    fichier.write_text(f"#!/bin/zsh -l\ncd -- {shlex.quote(str(depot))} && exec {shlex.quote(programme)}\n",
                       encoding="utf-8")
    fichier.chmod(0o700)
    return fichier


def ouvrir(quoi: str) -> tuple[bool, str]:
    """Les boutons « Ouvrir » de l'atelier : editeur, terminal, finder, claude, github."""
    oublier()
    depot = projet_du_moment()
    if depot is None:
        return False, "Je ne trouve aucun projet : ouvre un dossier dans Cursor, ou règle JERVIS_PROJETS."
    if quoi == "editeur":
        app = editeur()
        return (True, f"{depot.name} s'ouvre dans {app}.") if LANCER(["/usr/bin/open", "-a", app, str(depot)]) \
            else (False, f"{app} ne s'ouvre pas : est-elle installée ? (JERVIS_EDITEUR)")
    if quoi == "terminal":
        app = terminal()
        return (True, f"{depot.name} s'ouvre dans {app}.") if LANCER(["/usr/bin/open", "-a", app, str(depot)]) \
            else (False, f"{app} ne s'ouvre pas.")
    if quoi == "finder":
        return (True, f"{depot.name} s'ouvre dans le Finder.") if LANCER(["/usr/bin/open", str(depot)]) \
            else (False, "Le Finder ne l'ouvre pas.")
    if quoi == "claude":
        if not (programme := claude()):
            return False, "Claude Code n'est pas installé (curl -fsSL https://claude.ai/install.sh | bash)."
        try:
            script = _script_claude(depot, programme)
        except OSError:
            return False, "Je n'ai pas pu préparer le lancement de Claude Code."
        return (True, f"Claude Code s'ouvre dans {depot.name}.") \
            if LANCER(["/usr/bin/open", "-a", "Terminal", str(script)]) else (False, "Terminal ne s'ouvre pas.")
    if quoi == "github":
        if not (url := github(depot)):
            return False, f"{depot.name} n'a pas de dépôt GitHub (pas d'origin sur github.com)."
        return (True, "Sa page GitHub s'ouvre.") if LANCER(["/usr/bin/open", url]) else (False, "Le navigateur ne s'ouvre pas.")
    return False, "Je ne sais pas ouvrir ça."


def ouvrir_port(port: int) -> tuple[bool, str]:
    """Le bouton « Ouvrir » d'un serveur : http://localhost:port dans ton navigateur (seulement un serveur listé)."""
    if not any(s["port"] == port for s in serveurs()):
        return False, f"Plus rien n'écoute sur le port {port}."
    return (True, f"localhost:{port} s'ouvre.") if LANCER(["/usr/bin/open", f"http://localhost:{port}/"]) \
        else (False, "Le navigateur ne s'ouvre pas.")


# --- Tes serveurs de dev --------------------------------------------------------------------------------------

def _details(pids: list[int]) -> dict[int, dict[str, str]]:
    """Le programme (son chemin) et le dossier de travail de chaque pid (comme dev._details, sans asyncio)."""
    liste = ",".join(str(p) for p in sorted(set(pids)))
    infos: dict[int, dict[str, str]] = {p: {} for p in pids}
    for ligne in SORTIE("/bin/ps", "-o", "pid=,comm=", "-p", liste).splitlines():
        morceaux = ligne.strip().split(None, 1)
        if len(morceaux) == 2 and morceaux[0].isdigit():
            infos.setdefault(int(morceaux[0]), {})["chemin"] = morceaux[1].strip()
    pid = 0
    for ligne in SORTIE("/usr/sbin/lsof", "-a", "-p", liste, "-d", "cwd", "-F", "pn").splitlines():
        if ligne.startswith("p") and ligne[1:].isdigit():
            pid = int(ligne[1:])
        elif ligne.startswith("n") and pid:
            infos.setdefault(pid, {})["dossier"] = ligne[1:]
    return infos


def serveurs() -> list[dict[str, Any]]:
    """Ce qui écoute sur tes ports (node, python, rails…), un par port : ni macOS, ni une app, ni Steve lui-même
    (dev.refus_port), donc seulement ce qu'il peut arrêter."""
    ecoutes = [e for e in dev.lire_lsof(SORTIE("/usr/sbin/lsof", "-nP", "-iTCP", "-sTCP:LISTEN", "-F", "pcn"))
               if e["port"] < PORT_MAX]
    if not ecoutes:
        return []
    infos = _details([e["pid"] for e in ecoutes])
    par_port: dict[int, dict[str, Any]] = {}
    for e in ecoutes:
        i = infos.get(e["pid"], {})
        if dev.refus_port(e["port"], e, i.get("chemin", "")):
            continue
        s = par_port.setdefault(e["port"], {"port": e["port"], "commande": e["commande"], "pids": [],
                                            "projet": dev._projet_du_dossier(i.get("dossier", ""))})
        s["pids"].append(e["pid"])
    return list(par_port.values())


def arreter(port: int) -> tuple[bool, str]:
    """Le bouton « Arrêter » : SIGTERM à ce qui écoute sur ce port, seulement s'il est dans la liste."""
    oublier()
    s = next((s for s in serveurs() if s["port"] == port), None)
    if s is None:
        return False, f"Plus rien n'écoute sur le port {port}."
    for pid in s["pids"]:
        if pourquoi := TUER(pid):
            return False, f"Je ne peux pas arrêter {s['commande']} : {pourquoi}."
    return True, f"{s['commande']} s'arrête (port {port})."


# --- Ce que la page affiche -----------------------------------------------------------------------------------

def _depot(depot: Path) -> dict[str, Any]:
    e = dev.lire_status(SORTIE(*dev._git(depot, "status", "--porcelain=v2", "--branch", "--ignore-submodules=all")))
    return {k: e[k] for k in ("branche", "modifies", "nouveaux", "conflits", "avance", "retard")}


def _montrer(chemin: Path) -> str:
    try:
        return "~/" + str(chemin.relative_to(Path.home()))
    except ValueError:
        return str(chemin)


def etat() -> dict[str, Any]:
    """L'atelier pour la page : le projet du moment (et son état git), tes projets récents, les apps qui l'ouvrent,
    et tes serveurs de dev."""
    depot = projet_du_moment()
    projet = None
    if depot is not None:
        projet = {"nom": depot.name, "chemin": str(depot), "montre": _montrer(depot), "github": github(depot),
                  "git": _depot(depot) if (depot / ".git").exists() else None}
    return {"projet": projet, "choisi": depot is not None and depot == _choisi,
            "projets": [{"nom": p.name, "chemin": str(p), "montre": _montrer(p)} for p in projets()],
            "editeur": editeur(), "terminal": terminal(), "claude": claude() is not None,
            "serveurs": serveurs()}


def oublier() -> None:
    """Après un bouton : la prochaine demande de la page relit tout."""
    global _garde
    _garde = None


def etat_garde(frais: bool = False) -> dict[str, Any]:
    global _garde
    with _verrou:
        if frais or _garde is None or time.monotonic() - _garde[0] > GARDE_S:
            _garde = (time.monotonic(), etat())
        return _garde[1]
