"""Le tableau de bord : une page locale (http://127.0.0.1:8765) façon écran holographique.

Rien n'y est inventé : son état, vos derniers échanges, ce qu'il vient de faire et ses temps de réponse
(lus à la fin de jervis.log), son usage de Claude, sa voix, et l'état du Mac expliqué en clair.
On peut aussi lui écrire (le chat, chat.py) : il répond par écrit, sans un mot à voix haute.
La page Réglages (/reglages, reglages.py) y est servie aussi : son nom, ses langues, sa voix, ton compte Claude.

Le serveur n'écoute que sur cette machine, refuse les pages d'autres sites, et ne calcule rien tant que
la page n'est pas ouverte : la boucle vocale ne le sent pas. Ton téléphone y arrive par Tailscale (poche.py) :
la même page, un bouton pour lui parler, après un code à 6 chiffres donné une fois sur le Mac.
"""

from __future__ import annotations

import ast
import asyncio
import ctypes
import ctypes.util
import datetime as dt
import hmac
import html
import json
import os
import plistlib
import re
import secrets
import shutil
import statistics
import subprocess
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Callable

from . import chat, coder, coffre, compteur, config, deverrou, eveil, journee, ligne, reglages, poche, voix_locale

PAGE = Path(__file__).with_name("tableau.html")
FENETRE = Path(__file__).with_name("fenetre.html")   # la petite fenêtre flottante d'un agent de fond
# Des adresses qu'on a pu lui donner pour « la carte » d'un agent : elles mènent à la fenêtre au lieu d'un 404.
ALIAS_FENETRE = {"/card", "/card.html", "/fenetre.html", "/agent", "/agents"}
APPAIRAGE = Path(__file__).with_name("appairage.html")
REGLES = ("default-src 'none'; script-src 'nonce-{n}'; style-src 'nonce-{n}'; connect-src 'self' https://build-dm-bot.gugunava-konstantine.workers.dev; media-src 'self' blob:; img-src 'self' blob:; "
          "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
_PROXY = ("X-Forwarded-For", "X-Forwarded-Host", "X-Forwarded-Proto", "Tailscale-User-Login", "Tailscale-Funnel-Request")
# Depuis ton téléphone : le micro en pause, une conversation neuve, « Ton Mac » (rester éveillé, verrouiller, éteindre
# l'écran, le son et le volume, la musique, le mode sombre, masquer les autres apps, éjecter les disques) et le × d'un agent. Le reste ouvre un fichier sur l'écran du Mac : il
# n'aurait rien à y voir. (Voir l'écran et le presse-papiers passent par GET /capture et /presse-papiers.)
ACTIONS_MAC = {"eveil": eveil.rester_eveille, "verrouiller": eveil.verrouiller, "ecran": eveil.eteindre_ecran,
               "son": eveil.couper_son, "volume-moins": lambda: eveil.changer_volume(-eveil.PAS_VOLUME),
               "volume-plus": lambda: eveil.changer_volume(eveil.PAS_VOLUME), "musique": eveil.musique,
               "musique-suivant": lambda: eveil.musique("suivant"), "musique-precedent": lambda: eveil.musique("precedent"),
               "sombre": eveil.basculer_mode_sombre, "masquer": eveil.masquer_les_autres, "ejecter": eveil.ejecter_disques}
ACTIONS_DISTANTES = {"pause", "nouveau-chat", *ACTIONS_MAC}
JOURNAL = config.DOSSIER / "jervis.log"
FIN_DU_JOURNAL = 96 * 1024   # on ne relit que la fin du journal : assez pour une longue conversation
TOURS = 20                   # les derniers tours de parole montrés dans la colonne (elle défile)
HISTOIRE_PAGE = 40           # « Toutes vos conversations » : les échanges envoyés à la page, par paquet
CORPS_MAX = 20_000           # un message tapé (chat.TEXTE_MAX caractères, accents compris) tient largement dedans
MODES_ECRIRE = {"apres", "precise", "plutot", "parallele"}  # ce que tu fais de ton message s'il est occupé
PIECES_MAX = 6               # pièces jointes à un message
# Ce que ton téléphone ouvre d'un fichier partagé : montré tel quel, jamais exécuté comme une page du tableau.
TYPES_FICHIERS = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                  ".gif": "image/gif", ".webp": "image/webp", ".heic": "image/heic", ".txt": "text/plain",
                  ".md": "text/plain", ".csv": "text/csv", ".mp3": "audio/mpeg", ".m4a": "audio/mp4",
                  ".mp4": "video/mp4", ".mov": "video/quicktime", ".ics": "text/calendar", ".pkpass":
                  "application/vnd.apple.pkpass", ".docx": "application/vnd.openxmlformats-officedocument."
                  "wordprocessingml.document", ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}


def message_avec_pieces(texte: str, pieces: Any, position: Any) -> str:
    """Ton message, plus ce que ton téléphone y a joint : les fichiers déposés (seulement ceux de espace/telephone)
    et ta position, en lignes que ses consignes connaissent."""
    lignes: list[str] = []  # (les pièces d'abord : un long message coupé à chat.TEXTE_MAX ne les perd pas)
    depots = poche.DEPOTS.resolve()
    for chemin in (pieces if isinstance(pieces, list) else [])[:PIECES_MAX]:
        vrai = Path(str(chemin)).resolve() if isinstance(chemin, str) else None
        if vrai is not None and vrai.parent == depots and vrai.is_file():
            lignes.append(f"[Pièce jointe envoyée depuis ton téléphone : {vrai}]")
    if isinstance(position, dict):
        try:
            lat, lon = float(position["lat"]), float(position["lon"])
            precision = float(position.get("precision") or 0)
        except (KeyError, TypeError, ValueError):
            lat = lon = None
        if lat is not None and -90 <= lat <= 90 and -180 <= lon <= 180:
            lignes.append(f"[Position de son téléphone : {lat:.5f}, {lon:.5f} (± {precision:.0f} m)]")
    if isinstance(texte, str) and texte.strip():
        lignes.append(texte.strip())
    elif lignes:
        lignes.append("(Rien d'écrit : regarde ce que je t'envoie.)")
    return "\n".join(lignes)

# --- Ce que raconte jervis.log ----------------------------------------------------------------------

_COULEURS = re.compile(r"\x1b\[[0-9;]*m")
_TOI = re.compile(r"^🧑 Toi(?: \(([^)]*)\))? : (.*)$")
_OUTIL = re.compile(r"^\s*⚙️?\s+(\S+)(.*)$")
_CHRONO = re.compile(r"^\s*⏱ ([\d,]+) s\s+\((.*)\)\s*$")
_ETAPE = re.compile(r"^(.+?) ([\d,]+|\?)$")
_SERVEURS = {"jervis": config.PRENOM, "claude-in-chrome": "Chrome", "navigateur": "Navigateur", "mac": "Mac",
             "ecran": "Écran", "Google_Calendar": "Agenda", "Google_Drive": "Drive"}
# Ce que font les outils les plus fréquents, dit en français (les autres gardent leur nom).
_ACTIONS = {"trash thread": "mail à la corbeille", "search threads": "recherche de mails", "get thread": "lecture d'un mail",
            "send message": "envoi d'un mail", "create draft": "brouillon de mail", "reply": "réponse à un mail",
            "list events": "lecture de l'agenda", "create event": "nouveau rendez-vous", "update event": "rendez-vous modifié",
            "see": "regarde l'écran", "click": "clic", "type": "saisie au clavier", "window": "fenêtre", "dialog": "boîte de dialogue",
            "navigate": "ouvre une page", "browser navigate": "ouvre une page", "computer": "pilote la page",
            "read page": "lit la page", "get page text": "lit la page", "find": "cherche dans la page",
            "ecrire dans cursor": "prompt dans Cursor", "mettre a la corbeille": "à la corbeille",
            "effacer memoire": "efface sa mémoire", "memoire du mac": "mémoire vive du Mac",
            "verifier autorisations": "vérifie ses autorisations"}


# Une commande du terminal, telle qu'il l'a lancée : on n'en garde que le début, et jamais un mot de passe.
_SECRET = re.compile(
    r"(?i)(\b(?:[\w-]*(?:token|secret|passw(?:or)?d|passwd|pwd|api[_-]?key|apikey|auth\w*|bearer)[\w-]*)\b\s*[=:]\s*|"
    r"\b(?:bearer|basic)\s+|(?<=\s)-u\s+[^\s:]+:|--?(?:password|passwd|token|secret|api-key|key)[= ]\s*)(?:'[^']*'|\"[^\"]*\"|\S+)")
_PORTEUR = re.compile(r"(?i)\b(bearer|basic)\s+\S+")
_CLE_BRUTE = re.compile(r"\b(?:sk-[\w-]{8,}|gh[pousr]_\w{12,}|xox[abprs]-[\w-]{8,}|AKIA[0-9A-Z]{12,}|eyJ[\w-]{15,}\.[\w.-]+)")
COMMANDE_MAX = 140


def masquer_secrets(commande: str) -> str:
    """« curl -H 'Authorization: Bearer abc' … » → « curl -H 'Authorization: ••• … » : la page ne montre jamais un secret."""
    commande = _PORTEUR.sub(lambda m: m.group(1) + " •••", commande)
    commande = _SECRET.sub(lambda m: m.group(1) + "•••", commande)
    return _CLE_BRUTE.sub("•••", commande)


def lire_commande(reste: str) -> dict[str, str] | None:
    """Ce qui suit « ⚙️  Bash » dans le journal (un dict Python imprimé) → la commande et ce qu'elle voulait faire."""
    try:
        entree = ast.literal_eval(reste.strip())
    except (ValueError, SyntaxError, MemoryError, RecursionError):
        return None  # une ligne coupée ou étrange : on l'ignore plutôt que de la deviner
    if not isinstance(entree, dict) or not isinstance(entree.get("command"), str):
        return None
    commande = " ".join(masquer_secrets(entree["command"]).split())
    if not commande:
        return None
    if len(commande) > COMMANDE_MAX:
        commande = commande[:COMMANDE_MAX - 1].rstrip() + "…"
    but = entree.get("description")
    return {"commande": commande, "but": " ".join(but.split())[:90] if isinstance(but, str) else ""}


def _nombre(texte: str) -> float | None:
    try:
        return float(texte.replace(",", "."))
    except ValueError:
        return None


def nommer_outil(brut: str) -> tuple[str, str]:
    """« mcp__claude_ai_Gmail__trash_thread » → (« Gmail », « mail à la corbeille »)."""
    if not brut.startswith("mcp__"):
        return brut, ""
    _, serveur, *reste = brut.split("__")
    serveur = serveur.removeprefix("claude_ai_")
    nom = _SERVEURS.get(serveur) or re.sub(r"[_-]+", " ", serveur).strip().capitalize()
    action = re.sub(r"[_-]+", " ", "__".join(reste)).strip()
    return nom, _ACTIONS.get(action, action)


def lire_chrono(total: str, detail: str) -> dict[str, Any] | None:
    """« 5,3 s (fin de phrase 0,4 · texte 0,2 · Claude 1,8 · voix 2,9) » → le total et ses étapes, en secondes."""
    secondes = _nombre(total)
    if secondes is None:
        return None
    etapes, note = [], ""
    for morceau in detail.split(" · "):
        m = _ETAPE.match(morceau.strip())
        if not m:
            continue
        if m[1].startswith("vraie réponse"):  # un instant, pas une durée : il ne s'additionne pas aux étapes
            note = morceau.strip()
        elif (duree := _nombre(m[2])) is not None:
            etapes.append([m[1].removesuffix(" à"), duree])
    return {"total": secondes, "etapes": etapes, "note": note}


_ECRITS = {"écrit": "chat", "iPhone": "iPhone", "téléphone": "téléphone"}  # « 🧑 Toi (…) » : d'où venait ta demande


def lire_journal(texte: str) -> dict[str, Any]:
    """Les derniers tours de parole, ses dernières actions, ses dernières commandes et ses derniers temps de réponse.
    Après « ＋ Nouveau » (chat.NOUVELLE_CONVERSATION), les tours repartent de zéro ; « neuf » : rien depuis."""
    echanges: list[dict[str, str]] = []
    commandes: list[dict[str, str]] = []
    outils: list[dict[str, Any]] = []
    chronos: list[dict[str, Any]] = []
    lui = f"🤖 {config.PRENOM} : "
    lui_ecrit = tuple(f"🤖 {config.PRENOM} ({c}) : " for c in _ECRITS)  # le chat, iMessage, ou ton téléphone

    def tour(qui: str, phrase: str, ecrit: bool = False, canal: str = "") -> None:
        # Ses phrases d'une même réponse : un seul tour. Une réponse écrite reste à part (et en entier sur la page).
        if echanges and echanges[-1]["qui"] == qui and echanges[-1].get("ecrit", False) == ecrit and not ecrit:
            echanges[-1]["texte"] += " " + phrase
        else:
            echanges.append({"qui": qui, "texte": phrase, **({"ecrit": True, "canal": canal} if ecrit else {})})

    neuf = False
    for ligne in _COULEURS.sub("", texte).splitlines():
        if ligne.strip() == chat.NOUVELLE_CONVERSATION:
            echanges.clear()
            neuf = True
        elif m := _TOI.match(ligne):
            tour("toi", m[2], ecrit=m[1] in _ECRITS, canal=_ECRITS.get(m[1], "chat"))
        elif ligne.startswith(lui_ecrit):
            origine = ligne[len(f"🤖 {config.PRENOM} ("):].split(") : ", 1)[0]
            tour("steve", ligne.split(" : ", 1)[1].replace(" ⏎ ", "\n"), ecrit=True, canal=_ECRITS.get(origine, "chat"))
        elif ligne.startswith(lui):
            # Son annonce au démarrage n'est pas une réponse (l'ancienne tournure traîne encore dans le journal).
            if ligne[len(lui):] not in (config.ANNONCE, f"{config.PRENOM} en ligne."):
                tour("steve", ligne[len(lui):])
        elif m := _OUTIL.match(ligne):
            nom, action = nommer_outil(m[1])
            if m[1] == "Bash" and (commande := lire_commande(m[2])):
                commandes.append(commande)
            if outils and (outils[-1]["nom"], outils[-1]["action"]) == (nom, action):
                outils[-1]["fois"] += 1
            else:
                outils.append({"nom": nom, "action": action, "fois": 1})
        elif (m := _CHRONO.match(ligne)) and (chrono := lire_chrono(m[1], m[2])):
            chronos.append(chrono)
    return {"echanges": echanges[-TOURS:], "outils": outils[-6:], "commandes": commandes[-6:], "chronos": chronos[-24:],
            **({"neuf": True} if neuf and not echanges else {})}


def fin_du_journal(chemin: Path = JOURNAL) -> str:
    try:
        with chemin.open("rb") as f:
            taille = f.seek(0, os.SEEK_END)
            f.seek(max(0, taille - FIN_DU_JOURNAL))
            brut = f.read()
    except OSError:
        return ""
    texte = brut.decode("utf-8", errors="replace")
    return texte.split("\n", 1)[-1] if taille > FIN_DU_JOURNAL else texte  # la 1re ligne est sans doute coupée


# --- Toutes vos conversations (conversations.jsonl) -------------------------------------------------

_PREFIXE = re.compile(r"^\(([^()\n]{1,60})\)\s*")
_CANAUX = {"écrit": "chat", "iMessage": "iMessage", "WhatsApp": "WhatsApp", "téléphone": "téléphone"}
_RAPPORTS = re.compile(r"^(?:ta ronde|briefing réunion|tâche de fond terminée|\d+ tâches de fond viennent de finir|programmé)")


def lire_echange(i: int, e: dict[str, Any]) -> dict[str, Any]:
    """Une ligne de conversations.jsonl, prête pour la page : d'où venait ta demande (ta voix, le chat, iMessage,
    WhatsApp), ce qu'elle disait sans ses étiquettes « (écrit) (message vocal) … », et sa réponse."""
    toi, notes, canal = str(e.get("toi", "")), [], "voix"
    while len(notes) < 4 and (m := _PREFIXE.match(toi)):
        etiquette = m[1].strip()
        if etiquette in _CANAUX and canal == "voix":
            canal = _CANAUX[etiquette]
        else:
            notes.append(etiquette)
        toi = toi[m.end():]
    return {"i": i, "quand": str(e.get("quand", "")), "canal": canal, "notes": notes, "toi": toi.strip(),
            "steve": str(e.get("steve", "")), "rapport": any(_RAPPORTS.match(n) for n in notes)}


def lire_conversations(chemin: Path | None = None, avant: int | None = None, apres: int | None = None,
                       n: int = HISTOIRE_PAGE, cherche: str = "") -> dict[str, Any]:
    """Vos échanges, du plus ancien au plus récent : les `n` derniers (avant le numéro `avant`, ou après `apres`
    pour ne prendre que les nouveaux), ceux qui contiennent tous les mots de `cherche` (sans accents ni majuscules).
    Le numéro d'un échange, c'est sa ligne dans le fichier : il ne fait que grandir."""
    from . import outils   # ici et pas en haut : comme pour _souvenirs, le tableau ne charge ses outils qu'au besoin
    try:
        lignes = (chemin or outils.JOURNAL).read_text(encoding="utf-8").splitlines()
    except OSError:
        lignes = []
    mots = outils._sans_accents(cherche).split()[:8]
    fin = len(lignes) if avant is None else max(0, min(avant, len(lignes)))
    debut = 0 if apres is None else max(0, apres + 1)
    trouves: list[dict[str, Any]] = []
    for i in range(fin - 1, debut - 1, -1):
        try:
            e = json.loads(lignes[i])
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        echange = lire_echange(i, e)
        if mots and not all(m in outils._sans_accents(f"{echange['toi']} {echange['steve']}") for m in mots):
            continue
        trouves.append(echange)
        if len(trouves) > n:
            break
    return {"echanges": trouves[:n][::-1], "plus_anciens": len(trouves) > n, "fin": len(lignes)}


# --- Son usage de Claude ----------------------------------------------------------------------------

def usage() -> dict[str, Any]:
    """Son usage de Claude : la part utilisée de l'abonnement, et les 7 derniers jours en jetons (pas en dollars)."""
    jours = [{"jour": j["jour"], "jetons": j["jetons"], "appels": j["appels"]} for j in compteur.par_jour(7)]
    limites = []
    fenetres = compteur.lire_limites().get("fenetres", {})
    for genre in ("five_hour", "seven_day"):
        if f := fenetres.get(genre):
            retour = f.get("resets_at") or 0
            libre = retour and retour < time.time()  # la fenêtre a été remise à zéro depuis la dernière mesure
            limites.append({"nom": compteur.NOMS_LIMITES.get(genre, genre),
                            "part": 0.0 if libre else float(f.get("utilization") or 0),
                            "retour": "" if libre else compteur._heure(retour)})
    return {"jours": jours, "limites": limites}


# --- Le Mac (sans psutil) ---------------------------------------------------------------------------

class _Processeur:
    """Part du processeur occupée depuis la mesure d'avant (compteurs du noyau, comme le Moniteur d'activité)."""

    def __init__(self) -> None:
        self._avant: tuple[int, ...] | None = None
        try:
            self._libc = ctypes.CDLL(ctypes.util.find_library("c"))
            self._libc.mach_host_self.restype = ctypes.c_uint
            self._hote = self._libc.mach_host_self()
        except Exception:
            self._libc = None

    def _compteurs(self) -> tuple[int, ...] | None:
        if self._libc is None:
            return None
        valeurs, n = (ctypes.c_uint * 4)(), ctypes.c_uint(4)
        if self._libc.host_statistics(self._hote, 3, ctypes.byref(valeurs), ctypes.byref(n)) != 0:  # 3 = charge CPU
            return None
        return tuple(valeurs)  # utilisateur, système, inactif, basse priorité

    def part(self) -> float:
        maintenant, avant = self._compteurs(), self._avant
        self._avant = maintenant
        if maintenant and avant:
            ecarts = [(a - b) % 2**32 for a, b in zip(maintenant, avant)]
            if total := sum(ecarts):
                return 1 - ecarts[2] / total
        return min(1.0, os.getloadavg()[0] / (os.cpu_count() or 1))  # 1re mesure : la charge moyenne


def _sortie(*commande: str) -> str:
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def memoire_occupee() -> float | None:
    """Mémoire active + réservée + compressée, sur la mémoire totale (le « utilisée » du Moniteur d'activité)."""
    texte = _sortie("vm_stat")
    page = re.search(r"page size of (\d+) bytes", texte)
    pages = dict(re.findall(r"^(.+?):\s+(\d+)\.", texte, re.MULTILINE))
    try:
        occupees = sum(int(pages[k]) for k in ("Pages active", "Pages wired down", "Pages occupied by compressor"))
        return min(1.0, occupees * int(page[1]) / (os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")))
    except (KeyError, TypeError, ValueError, OSError):
        return None


def batterie() -> dict[str, Any] | None:
    """{"part": 0.83, "secteur": True, "reste": 200, "charge": False}, ou None sur un Mac sans batterie.

    `reste` : les minutes avant qu'elle soit vide (ou pleine, si elle charge), quand macOS a une estimation."""
    texte = _sortie("pmset", "-g", "batt")
    if m := re.search(r"(\d+)%", texte):
        reste = re.search(r"(\d+):(\d+) remaining", texte)
        return {"part": int(m[1]) / 100, "secteur": "AC Power" in texte,
                "reste": _minutes(reste) if reste and "no estimate" not in texte else None,
                "charge": bool(re.search(r";\s*charging", texte))}
    return None


def _minutes(m: re.Match) -> int | None:
    minutes = int(m[1]) * 60 + int(m[2])
    return minutes if minutes <= 15 * 60 else None  # « 20:00 » juste après le débranchement : pas encore une estimation


_PRESSIONS = {1: "normale", 2: "tendue", 4: "critique"}


def pression_memoire() -> str | None:
    """Le signal du noyau : « normale », « tendue » (il compresse et écrit sur le disque) ou « critique »."""
    try:
        return _PRESSIONS.get(int(_sortie("/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level").strip()))
    except ValueError:
        return None


def swap_go() -> float | None:
    """La mémoire que macOS a dû poser sur le disque, faute de place (en Go)."""
    m = re.search(r"used = ([\d.]+)M", _sortie("/usr/sbin/sysctl", "-n", "vm.swapusage"))
    return round(float(m[1]) / 1024, 1) if m else None


def allume_depuis() -> int | None:
    """Les secondes depuis que le Mac a démarré."""
    m = re.search(r"sec = (\d+)", _sortie("/usr/sbin/sysctl", "-n", "kern.boottime"))
    return max(0, int(time.time()) - int(m[1])) if m else None


def _nom_app(pid: int, chemin: str) -> str:
    if pid == os.getpid():
        return config.PRENOM  # le tableau tourne dans son processus : c'est lui
    if m := re.search(r"/([^/]+)\.app/", chemin):  # « Cursor Helper (Renderer) » compte pour Cursor
        return m[1]
    return os.path.basename(chemin)


def apps_actives(combien: int = 3) -> dict[str, list]:
    """Les apps qui prennent le plus de processeur (part du Mac entier) et de mémoire (en Go), leurs aides comprises."""
    coeurs = os.cpu_count() or 1
    processeur: dict[str, float] = {}
    memoire: dict[str, float] = {}
    for ligne in _sortie("/bin/ps", "-Ao", "pid=,pcpu=,rss=,comm=").splitlines():
        morceaux = ligne.split(None, 3)
        if len(morceaux) < 4:
            continue
        try:
            pid, cpu, rss = int(morceaux[0]), float(morceaux[1].replace(",", ".")), int(morceaux[2])
        except ValueError:
            continue
        nom = _nom_app(pid, morceaux[3])
        processeur[nom] = processeur.get(nom, 0.0) + cpu / 100 / coeurs
        memoire[nom] = memoire.get(nom, 0.0) + rss / 1024 / 1024
    def tete(d: dict[str, float], n: int) -> list:
        return [{"nom": k, "part": round(v, n)} for k, v in sorted(d.items(), key=lambda kv: -kv[1])[:combien]]
    return {"processeur": tete(processeur, 3), "memoire": tete(memoire, 1)}


class _Reseau:
    """Ce qui passe par le Wi-Fi ou le câble, en octets par seconde, depuis la mesure d'avant."""

    def __init__(self) -> None:
        self._avant: tuple[float, int, int] | None = None

    @staticmethod
    def _compteurs() -> tuple[int, int] | None:
        recu = envoye = 0
        vus = False
        for ligne in _sortie("/usr/sbin/netstat", "-ibn").splitlines():
            morceaux = ligne.split()
            if len(morceaux) < 8 or not morceaux[0].startswith("en") or "<Link#" not in ligne:
                continue
            try:  # depuis la fin : l'adresse matérielle manque parfois au milieu
                recu, envoye, vus = recu + int(morceaux[-5]), envoye + int(morceaux[-2]), True
            except ValueError:
                continue
        return (recu, envoye) if vus else None

    def debit(self) -> dict[str, float] | None:
        maintenant, compteurs = time.monotonic(), self._compteurs()
        avant = self._avant
        self._avant = (maintenant, *compteurs) if compteurs else None
        if not (compteurs and avant) or maintenant - avant[0] < 0.5:
            return None
        duree = maintenant - avant[0]
        return {"recu": max(0, round((compteurs[0] - avant[1]) / duree)),
                "envoye": max(0, round((compteurs[1] - avant[2]) / duree))}


# --- Le tableau -------------------------------------------------------------------------------------

class Tableau:
    """Ce que la page affiche, et le petit serveur qui le lui donne."""

    def __init__(self, etat, actions: dict[str, Callable[[], None]] | None = None, journal: Path = JOURNAL) -> None:
        self.etat = etat                 # l'Etat du mode vocal (son nom d'état, et ses oreilles)
        self.actions = actions or {}     # les boutons de la page : {"pause": …, "memoire": …}
        self.journal = journal
        self.jeton = secrets.token_urlsafe(24)  # la page le reçoit ; un autre site ne peut pas le lire
        self.port: int | None = None
        self._processeur = _Processeur()
        self._reseau = _Reseau()
        self._garde: dict[str, tuple[float, Any]] = {}
        self._verrou = threading.RLock()  # ré-entrant : « systeme » demande « batterie »
        self.fenetre_demande: dict[str, Any] = {"n": None, "v": 0}  # l'agent que Steve veut montrer dans la fenêtre

    def _gardé(self, cle: str, duree: float, fabrique: Callable[[], Any]) -> Any:
        """Une valeur recalculée au plus toutes les `duree` secondes, et seulement si la page la demande."""
        with self._verrou:
            quand, valeur = self._garde.get(cle, (0.0, None))
            if time.monotonic() - quand > duree:
                valeur = fabrique()
                self._garde[cle] = (time.monotonic(), valeur)
            return valeur

    def pouls(self) -> dict[str, Any]:
        """Ce qui bouge vite : son état, et le volume de sa voix et du micro (pour l'anneau)."""
        oreilles = self.etat.oreilles
        ecoute = oreilles is not None and not oreilles.en_pause
        enceinte = getattr(oreilles, "haut_parleur", None) if ecoute else None
        return {"etat": self.etat.nom,
                "voix": round(float(getattr(enceinte, "niveau", 0.0)), 4),
                "micro": round(float(getattr(oreilles, "niveau", 0.0)), 4) if ecoute else 0.0}

    def _du_journal(self) -> dict[str, list]:
        try:
            marque = self.journal.stat()
            cle = (marque.st_mtime_ns, marque.st_size)
        except OSError:
            cle = None
        with self._verrou:
            quand, valeur = self._garde.get("journal", (None, None))
            if quand != cle or valeur is None:
                valeur = lire_journal(fin_du_journal(self.journal))
                self._garde["journal"] = (cle, valeur)
            return valeur

    def _systeme(self) -> dict[str, Any]:
        disque = shutil.disk_usage(Path.home())
        memoire = memoire_occupee()
        try:
            total_memoire = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 1024**3
        except (OSError, ValueError):
            total_memoire = None
        return {"processeur": round(self._processeur.part(), 3), "memoire": memoire,
                "memoire_go": [round(memoire * total_memoire, 1), round(total_memoire)]
                              if memoire is not None and total_memoire else None,
                "pression": self._gardé("pression", 5, pression_memoire),
                "swap_go": self._gardé("swap", 5, swap_go),
                "disque": round(disque.used / disque.total, 3),
                "disque_go": [round(disque.free / 1e9), round(disque.total / 1e9)],  # en Go « du Finder » (10⁹)
                "batterie": self._gardé("batterie", 30, batterie),
                "apps": self._gardé("apps", 5, apps_actives),
                "reseau": self._reseau.debit(),
                "allume": self._gardé("allume", 60, allume_depuis)}

    @staticmethod
    def _voix() -> dict[str, Any]:
        """Quelle voix il a en ce moment : sa voix locale, la voix neuronale (ligne directe ou chemin classique),
        ou celle du Mac."""
        return {"neuronale": bool(config.VOIX_NEURONALE), "directe": bool(config.VOIX_DIRECTE),
                "en_repos": bool(config.VOIX_DIRECTE) and not ligne.disponible(), "lignes": ligne.ouvertes(),
                "locale": config.VOIX_LOCALE if voix_locale.prete() else None}

    @staticmethod
    def _mac() -> dict[str, Any]:
        """« Ton Mac » : gardé éveillé ou pas (depuis, jusqu'à), son son coupé ou pas et son volume (None : on ne
        sait pas), la musique ouverte (None : aucune) et le mode sombre."""
        return {"eveil": eveil.etat(), "son_coupe": eveil.son_coupe(), "volume": eveil.volume(),
                "musique": eveil.musique_etat(), "sombre": eveil.mode_sombre()}

    def _ton_mac(self, nom: str) -> None:
        ACTIONS_MAC[nom]()
        with self._verrou:
            self._garde.pop("mac", None)  # la page voit le nouvel état tout de suite

    def action(self, nom: str) -> Callable[[], None] | None:
        """Ce que fait un bouton : ceux de la barre (pause, mémoire…), ou « annuler-agent-3 » (le × d'un agent)."""
        if nom in self.actions:
            return self.actions[nom]
        if nom == "reglages":
            return lambda: self.ouvrir("reglages")
        if nom == "nouveau-chat":
            return chat.MESSAGERIE.nouveau_chat
        if nom in ACTIONS_MAC:
            return lambda: self._ton_mac(nom)
        if m := re.fullmatch(r"annuler-agent-(\d{1,6})", nom):
            taches = getattr(self.etat, "taches", None)
            if taches is not None:
                return lambda: taches.annuler_depuis_un_fil(int(m.group(1)))
        if m := re.fullmatch(r"fenetre-agent-(\d{1,6})", nom):  # l'icône d'un agent : sa fenêtre flottante
            # Dans un fil à part : la 1re fois, la petite app se compile (~30 s), la page n'a pas à attendre.
            return lambda: threading.Thread(target=self.ouvrir_fenetre, args=(int(m.group(1)),), daemon=True,
                                            name="jervis-fenetre").start()
        return None

    def arreter(self, tout: bool = False) -> bool:
        """Le bouton STOP : il se tait et lâche la réponse en cours ; `tout` annule aussi ses agents de fond.
        Faux s'il n'y avait personne à arrêter (il démarre, ou le chat n'est pas branché, et aucun agent)."""
        agents = 0
        if tout and (taches := getattr(self.etat, "taches", None)) is not None:
            agents = taches.annuler_tout_depuis_un_fil()
        return chat.MESSAGERIE.arreter() or agents > 0

    def _agents(self) -> list[dict[str, Any]]:
        """Les agents de fond que Steve a lancés : ceux qui tournent, puis les derniers finis."""
        taches = getattr(self.etat, "taches", None)
        try:
            return taches.etat() if taches is not None else []
        except Exception:  # un agent qui change pendant qu'on le lit : la page le redemandera dans 1,5 s
            return []

    @staticmethod
    def _connecteurs() -> list[dict[str, str]]:
        """Chrome et les connecteurs qu'il utilise, avec ce que Claude Code en a dit la dernière fois (« connected »,
        « needs-auth », « failed »…). Un connecteur dont il n'a pas encore parlé : « inconnu »."""
        from . import brain   # ici et pas en haut : le tableau ne charge Claude que quand la page le demande
        noms = {"claude-in-chrome": "Chrome"}
        facultatifs = [c for c in config.CONNECTEURS_FACULTATIFS if c in brain.STATUT_SERVEURS]  # s'il en a vu un
        for brut in [*config.CONNECTEURS, *facultatifs]:
            court = brut.removeprefix("claude.ai ").strip()
            noms[brut] = _SERVEURS.get(court.replace(" ", "_"), court)
        return [{"nom": nom, "statut": brain.STATUT_SERVEURS.get(brut, ("inconnu", 0))[0]} for brut, nom in noms.items()]

    def _bilan_agents(self) -> dict[str, int]:
        """Combien d'agents lancés, en cours, finis, en échec, annulés depuis son démarrage."""
        taches = getattr(self.etat, "taches", None)
        try:
            return taches.bilan() if taches is not None else {}
        except Exception:
            return {}

    def instantane(self) -> dict[str, Any]:
        """Tout ce que la page affiche (elle le redemande toutes les secondes et demie)."""
        lu = self._du_journal()
        totaux = [c["total"] for c in lu["chronos"]]
        oreilles = self.etat.oreilles
        return {"prenom": config.PRENOM, "etat": self.etat.nom,
                "micro_en_pause": bool(oreilles is not None and oreilles.en_pause),
                **lu, "mediane": round(statistics.median(totaux), 2) if totaux else None,
                "usage": self._gardé("usage", 5, usage),
                "systeme": self._gardé("systeme", 2, self._systeme),
                "voix": self._voix(),
                "mac": self._gardé("mac", 10, self._mac),
                "souvenirs": self._gardé("souvenirs", 10, _souvenirs),
                "agents": self._agents(), "bilan_agents": self._bilan_agents(),
                "connecteurs": self._gardé("connecteurs", 5, self._connecteurs)}

    def page(self, distant: bool = False) -> tuple[str, str]:
        """La page et son `nonce` (seul le script qui le porte a le droit de tourner). `distant` : ouverte sur ton
        téléphone (le bouton pour lui parler au premier plan, sans ce qui n'a de sens que devant le Mac)."""
        nonce = secrets.token_urlsafe(16)
        return (PAGE.read_text(encoding="utf-8").replace("__NONCE__", nonce).replace("__JETON__", self.jeton)
                .replace("__DISTANT__", "oui" if distant else "non")
                .replace("__PAROLE_MAX__", str(int(config.TELEPHONE_PAROLE_MAX_S)))
                .replace("__PRENOM__", html.escape(config.PRENOM, quote=True))), nonce

    def page_fenetre(self) -> tuple[str, str]:
        """La petite fenêtre flottante (fenetre.html) et son `nonce`."""
        nonce = secrets.token_urlsafe(16)
        return (FENETRE.read_text(encoding="utf-8").replace("__NONCE__", nonce).replace("__JETON__", self.jeton)
                .replace("__PRENOM__", html.escape(config.PRENOM, quote=True))), nonce

    def fil_agent(self, numero: int | None, depuis: int) -> dict[str, Any]:
        """Le fil d'un agent pour la fenêtre (fond.Taches.fil) ; rien si Steve n'a pas d'agents."""
        taches = getattr(self.etat, "taches", None)
        try:
            fil = taches.fil(numero, depuis) if taches is not None else {"agents": [], "agent": None, "evenements": []}
        except Exception:  # un agent qui change pendant qu'on le lit : la fenêtre redemande dans une seconde
            fil = {"agents": [], "agent": None, "evenements": [], "reessayer": True}
        return {**fil, "demande": dict(self.fenetre_demande)}

    def ouvrir_fenetre(self, numero: int | None = None) -> str:
        """La petite fenêtre flottante (toujours au premier plan) sur l'agent `numero` (sinon le plus récent en
        cours). Rend ce qui s'est passé, en une phrase ; vide si le tableau ne tourne pas."""
        if self.port is None:
            return ""
        if numero is not None:  # la fenêtre déjà ouverte le voit à sa prochaine question et passe sur lui
            self.fenetre_demande = {"n": numero, "v": self.fenetre_demande["v"] + 1}
        app = construire_fenetre()
        if app is not None:
            subprocess.Popen(["open", "-a", str(app), "--args", str(self.port)])
            return "La fenêtre flottante est ouverte (toujours au premier plan)."
        adresse = self.adresse + "fenetre"  # pas de swiftc : une petite fenêtre Chrome, mais pas au premier plan
        if Path("/Applications/Google Chrome.app").exists():
            subprocess.Popen(["open", "-na", "Google Chrome", "--args", f"--app={adresse}", "--window-size=420,380"])
        else:
            subprocess.Popen(["open", adresse])
        return ("La fenêtre est ouverte dans Chrome, mais pas toujours au premier plan : il manque swiftc "
                "(xcode-select --install) pour la vraie fenêtre flottante.")

    @staticmethod
    def appairage() -> tuple[str, str]:
        """La page où ton téléphone donne le code affiché sur le Mac (elle ne reçoit pas le jeton)."""
        nonce = secrets.token_urlsafe(16)
        return (APPAIRAGE.read_text(encoding="utf-8").replace("__NONCE__", nonce)
                .replace("__PRENOM__", html.escape(config.PRENOM, quote=True))), nonce

    @property
    def adresse(self) -> str:
        return f"http://127.0.0.1:{self.port}/"

    def demarrer(self, port: int = config.TABLEAU_PORT) -> bool:
        global _actif
        tableau = self

        class Requete(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"  # la page garde la connexion ouverte : pas de poignée de main à chaque pouls

            def log_message(self, *_args) -> None:  # sinon chaque pouls écrirait une ligne dans jervis.log
                pass

            def _ou(self) -> str | None:
                """« local » : la page ouverte sur le Mac. « telephone » : arrivée par tailscale serve, sous le nom du
                Mac sur ton réseau Tailscale (jamais par Funnel, donc jamais depuis Internet). None : tout le reste,
                dont un autre site qui ferait pointer son nom de domaine vers 127.0.0.1 (DNS rebinding)."""
                hote = self.headers.get("Host", "")
                passe_par_tailscale = any(self.headers.get(e) is not None for e in _PROXY)
                if hote in {f"127.0.0.1:{port}", f"localhost:{port}"} and not passe_par_tailscale:
                    return "local"  # (un appareil du réseau qui mentirait sur Host arrive quand même par le proxy)
                if self.headers.get("Tailscale-Funnel-Request") is None and poche.vient_du_telephone(hote):
                    origine = self.headers.get("Origin")
                    if origine is None or origine == "https://" + hote.strip().lower().removesuffix(":443"):
                        return "telephone"
                return None

            def _connu(self) -> bool:
                return poche.connu(self.headers.get("Cookie", ""))

            def _chez_nous(self) -> bool:
                ou = self._ou()
                return ou == "local" or (ou == "telephone" and self._connu())

            def _repondre(self, code: int, corps: bytes = b"", genre: str = "text/plain", en_plus: dict = {}) -> None:
                self.send_response(code)
                binaire = genre.startswith(("image/", "audio/", "video/")) or genre in {
                    "application/pdf", "application/octet-stream", "application/vnd.apple.pkpass"} or "officedocument" in genre
                for nom, valeur in {"Content-Type": genre if binaire else f"{genre}; charset=utf-8", "Content-Length": str(len(corps)),
                                    "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", **en_plus}.items():
                    self.send_header(nom, valeur)
                self.end_headers()
                self.wfile.write(corps)

            def _json(self, donnees: Any) -> None:
                self._repondre(200, json.dumps(donnees, ensure_ascii=False).encode(), "application/json")

            def _html(self, page_et_nonce: tuple[str, str]) -> None:
                page, nonce = page_et_nonce
                self._repondre(200, page.encode(), "text/html",
                               {"Content-Security-Policy": REGLES.format(n=nonce), "Referrer-Policy": "no-referrer"})

            def _jeton_ok(self) -> bool:
                return self._chez_nous() and hmac.compare_digest(self.headers.get("X-Jeton", ""), tableau.jeton)

            def do_GET(self) -> None:
                chemin, _, requete = self.path.partition("?")
                ou = self._ou()
                if ou is None:
                    self._repondre(403)
                elif chemin == "/icone.png":  # son anneau sur l'écran d'accueil du téléphone (rien de personnel)
                    self._repondre(200, poche.icone(), "image/png", {"Cache-Control": "max-age=86400"})
                elif ou == "telephone" and not self._connu():  # un téléphone pas encore présenté : le code, rien d'autre
                    if chemin == "/":
                        self._html(tableau.appairage())
                    else:
                        self._repondre(403)
                elif chemin == "/chat":  # vos messages écrits : seulement pour la page (qui a le jeton)
                    if not self._jeton_ok():
                        self._repondre(403)
                        return
                    v = re.fullmatch(r"depuis=(\d{1,12})", requete)
                    self._json(chat.MESSAGERIE.depuis(int(v[1]) if v else 0))
                elif chemin == "/conversations":  # tout votre historique : seulement pour la page (qui a le jeton)
                    if not self._jeton_ok():
                        self._repondre(403)
                        return
                    q = urllib.parse.parse_qs(requete, max_num_fields=8)

                    def nombre(cle: str) -> int | None:
                        v = q.get(cle, [""])[0]
                        return int(v) if v.isdigit() and len(v) <= 12 else None
                    self._json(lire_conversations(avant=nombre("avant"), apres=nombre("apres"),
                                                  n=min(nombre("n") or HISTOIRE_PAGE, 200),
                                                  cherche=q.get("q", [""])[0][:200]))
                elif chemin == "/voix":  # sa réponse dite avec sa voix, pour ton téléphone (le choix « Sa voix »)
                    n = re.fullmatch(r"n=(\d{1,12})", requete)
                    if not self._jeton_ok():
                        self._repondre(403)
                    elif not n:
                        self._repondre(400)
                    elif fichier := poche.vocal(int(n[1])):
                        self._repondre(200, fichier.read_bytes(), "audio/mp4")
                    else:
                        self._repondre(404)  # rien à dire, ou sa voix n'a pas pu : la page lit avec celle de l'iPhone
                elif m := re.fullmatch(r"/fichier/([A-Za-z0-9_-]{16,40})", chemin):  # un fichier que Steve t'a envoyé
                    # (le lien vaut comme clé, une heure, et seulement avec le cookie de ton téléphone ou sur le Mac)
                    fichier = poche.fichier_partage(m[1])
                    if fichier is None:
                        self._repondre(404, "Ce lien a expiré : redemande-le à Steve.".encode())
                        return
                    genre = TYPES_FICHIERS.get(fichier.suffix.lower(), "application/octet-stream")
                    nom = urllib.parse.quote(fichier.name)
                    self._repondre(200, fichier.read_bytes(), genre, {
                        "Content-Disposition": f"{'inline' if genre != 'application/octet-stream' else 'attachment'}; "
                                               f"filename*=UTF-8''{nom}",
                        "Content-Security-Policy": "sandbox; default-src 'none'; img-src 'self'; media-src 'self'; "
                                                   "style-src 'unsafe-inline'"})
                elif chemin in {"/capture", "/presse-papiers"}:  # l'écran du Mac, son presse-papiers : pour la page
                    if not self._jeton_ok():                       # seulement (jamais pour Claude)
                        self._repondre(403)
                    elif chemin == "/capture":
                        if ou == "telephone":
                            chat.MESSAGERIE.ajouter("info", "📱 Ton téléphone a regardé l'écran du Mac.")
                        if image := eveil.capture_ecran():
                            self._repondre(200, image, "image/jpeg")
                        else:
                            self._repondre(503, "Pas d'image : le Mac dort, ou l'écran n'est pas autorisé.".encode())
                    else:
                        self._json({"texte": eveil.presse_papiers()})
                elif chemin == "/journee":  # « Ma journée » : rappels, météo, batterie, rendez-vous (pour la page)
                    if not self._jeton_ok():
                        self._repondre(403)
                    else:
                        frais = urllib.parse.parse_qs(requete).get("frais") == ["1"]
                        self._json({**journee.journee(frais=frais), "echanges": _souvenirs()["echanges_du_jour"]})
                elif chemin == "/coder":  # l'atelier : ton projet du moment, tes serveurs de dev (pour la page)
                    if not self._jeton_ok():
                        self._repondre(403)
                    else:
                        self._json(coder.etat_garde(frais=urllib.parse.parse_qs(requete).get("frais") == ["1"]))
                elif chemin == "/fenetre":  # la petite fenêtre flottante d'un agent de fond
                    self._html(tableau.page_fenetre())
                elif chemin in ALIAS_FENETRE:
                    self._repondre(302, en_plus={"Location": "/fenetre"})
                elif chemin == "/agents/fil":  # ce que fait un agent, ligne à ligne (pour la fenêtre, qui a le jeton)
                    if not self._jeton_ok():
                        self._repondre(403)
                        return
                    q = urllib.parse.parse_qs(requete, max_num_fields=4)
                    n, depuis = q.get("n", [""])[0], q.get("depuis", [""])[0]
                    self._json(tableau.fil_agent(int(n) if n.isdigit() and len(n) <= 6 else None,
                                                 int(depuis) if depuis.isdigit() and len(depuis) <= 12 else 0))
                elif chemin == "/pouls":
                    self._json(tableau.pouls())
                elif chemin == "/etat":
                    self._json(tableau.instantane())
                elif chemin == "/todo":  # la to-do de la page : ~/Jervis/espace/todo.json, relue à chaque fois
                    try:
                        self._json(json.loads((Path.home() / "Jervis/espace/todo.json").read_text()))
                    except (OSError, ValueError):
                        self._json([])
                elif chemin == "/telephone":  # le Mac seulement : où en sont tes téléphones
                    if ou != "local" or not self._jeton_ok():
                        self._repondre(403)
                        return
                    self._json({"actif": config.TELEPHONE, "tailscale": poche.tailscale() is not None,
                                "adresse": poche.nom_sur_tailnet(), "appareils": poche.combien()})
                elif chemin == "/reglages" or chemin.startswith("/reglages/"):
                    if ou != "local":  # ton compte Claude et ses réglages ne se changent que devant le Mac
                        self._repondre(403)
                    elif chemin == "/reglages":
                        page, nonce = reglages.page(tableau.jeton)
                        self._repondre(200, page.encode(), "text/html",
                                       {"Content-Security-Policy": reglages.regles(nonce)})
                    elif not self._jeton_ok():
                        self._repondre(403)
                    else:
                        self._repondre(*reglages.traiter("GET", chemin))
                elif chemin == "/":
                    self._html(tableau.page(distant=ou == "telephone"))
                else:
                    self._repondre(404)

            def _lire_json(self, corps: bytes) -> dict:
                try:
                    donnees = json.loads(corps.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    return {}
                return donnees if isinstance(donnees, dict) else {}

            def do_POST(self) -> None:
                try:
                    taille = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    taille = -1
                limite = (poche.AUDIO_MAX if self.path == "/parler" else
                          int(config.DEPOT_MAX_MO * 1024 * 1024) if self.path == "/deposer" else CORPS_MAX)
                if not 0 <= taille <= limite:  # trop gros : on ne le lit pas, et on ferme la connexion
                    self.close_connection = True
                    self._repondre(413, en_plus={"Connection": "close"})
                    return
                corps = self.rfile.read(taille)
                ou = self._ou()
                if self.path == "/appairer":  # ton téléphone donne le code affiché sur le Mac
                    genre = self.headers.get("Content-Type", "").split(";")[0].strip().lower()
                    jeton = (poche.essayer_code(str(self._lire_json(corps).get("code", "")),
                                                    poche.nom_appareil(self.headers.get("User-Agent", "")))
                             if ou == "telephone" and genre == "application/json" else None)
                    if jeton:
                        self._repondre(204, en_plus={"Set-Cookie": poche.cookie(jeton)})
                    else:
                        self._repondre(403)
                elif not self._jeton_ok():
                    self._repondre(403)
                elif self.path in {"/telephone", "/telephone/oublier"}:  # les boutons du Mac, jamais du téléphone
                    if ou != "local":
                        self._repondre(403)
                    elif self.path == "/telephone":
                        self._json(poche.publier(port))
                    else:
                        oublies = poche.oublier()
                        poche.depublier()
                        self._json({"oublies": oublies})
                elif self.path == "/parler":  # ta voix depuis le téléphone : Whisper la transcrit ici, sur le Mac
                    try:
                        texte = poche.transcrire(corps)
                    except ValueError:
                        self._repondre(400, "Je n'ai pas pu lire cet enregistrement.".encode())
                        return
                    if not texte:
                        self._json({"texte": ""})
                    elif n := chat.MESSAGERIE.recevoir_numero(texte, "téléphone" if ou == "telephone" else "écrit",
                                                               dit=True):
                        if ou == "telephone":
                            poche.telephone_occupe("attend")  # le Mac ne te répondra pas en plus à voix haute
                        self._json({"texte": texte, "n": n})
                    else:
                        self._repondre(503, "Il n'écoute pas encore (il démarre, ou il est en pause).".encode())
                elif self.path == "/deposer":  # une photo ou un fichier de ton téléphone, rangé sur le Mac
                    try:
                        nom = urllib.parse.unquote(self.headers.get("X-Nom", ""))[:200]
                        chemin_depot = poche.deposer(corps, nom)
                    except ValueError as e:
                        self._repondre(400, str(e).encode())
                    else:
                        self._json({"chemin": str(chemin_depot), "nom": chemin_depot.name})
                elif m := re.fullmatch(r"/geste/(\d{1,12})/fait", self.path):  # tu as touché le bouton d'un geste
                    self._repondre(204 if chat.MESSAGERIE.geste_fait(int(m[1])) else 404)
                elif m := re.fullmatch(r"/agent/(\d{1,6})/dire", self.path):  # « Lui dire… » sur la carte d'un agent
                    texte = self._lire_json(corps).get("texte", "")
                    taches = getattr(tableau.etat, "taches", None)
                    if not isinstance(texte, str) or not texte.strip():
                        self._repondre(400)
                    elif taches is None or not taches.dire_depuis_un_fil(int(m[1]), texte):
                        self._repondre(410)
                    else:
                        chat.MESSAGERIE.ajouter("info", f"Dit à l'agent {m[1]} : « {coffre.masquer(' '.join(texte.split()), phrases=True)[:300]} »")
                        self._repondre(204)
                elif self.path == "/ecrire":
                    d = self._lire_json(corps)
                    texte = message_avec_pieces(d.get("texte", ""), d.get("pieces"), d.get("position"))
                    mode = d.get("mode") if d.get("mode") in MODES_ECRIRE else "apres"
                    if not texte.strip():
                        self._repondre(400)
                    elif not (n := chat.MESSAGERIE.recevoir_en_mode(texte, "téléphone" if ou == "telephone" else "écrit",
                                                                     mode)):
                        self._repondre(503, "Il n'écoute pas encore (il démarre, ou il est en pause).".encode())
                    else:
                        if ou == "telephone":
                            poche.telephone_occupe("attend")
                        self._json({"n": n})  # le téléphone lira à voix haute la réponse qui suit ta bulle
                elif self.path == "/mac/deverrouiller":  # ton mot de passe, de ton téléphone à l'écran de verrouillage
                    if ou != "telephone":  # seulement de ton téléphone appairé (sur le Mac, tu as le clavier)
                        self._repondre(403)
                    else:  # ni gardé, ni noté, ni montré à Claude : il passe de ce corps au clavier, c'est tout
                        self._json(asyncio.run(deverrou.deverrouiller(
                            self._lire_json(corps).get("mot_de_passe", ""),
                            poche.nom_appareil(self.headers.get("User-Agent", "")))))
                elif self.path == "/au-telephone":  # ton téléphone t'écoute, ou lit sa réponse : le Mac se tait
                    d = self._lire_json(corps)
                    if ou != "telephone":
                        self._repondre(403)
                    else:
                        self._repondre(204 if poche.telephone_occupe(str(d.get("etat", "")), d.get("s", 0)) else 400)
                elif self.path in {"/stop", "/stop/tout"}:  # le gros bouton rouge : il se tait, tout de suite
                    self._repondre(204 if tableau.arreter(tout=self.path == "/stop/tout") else 503)
                elif self.path in {"/reglages", "/reglages/claude"}:
                    if ou != "local":
                        self._repondre(403)
                    else:
                        self._repondre(*reglages.traiter("POST", self.path, corps))
                elif self.path == "/journee/ville":  # la ville de ta météo (un nom vide l'oublie)
                    trouvee = journee.choisir_ville(str(self._lire_json(corps).get("ville", "")))
                    if trouvee is None:
                        self._repondre(404)
                    else:
                        self._json({"nom": trouvee.get("nom")})
                elif self.path == "/presse-papiers":  # du texte de ton téléphone, prêt à coller sur le Mac (⌘V)
                    texte = self._lire_json(corps).get("texte", "")
                    self._repondre(204 if eveil.vers_presse_papiers(texte) else 400)
                elif self.path == "/coder/projet":  # le projet de l'atelier (un vide : il suit Cursor)
                    ok = coder.choisir(str(self._lire_json(corps).get("chemin", "")))
                    self._repondre(204 if ok else 404)
                elif m := re.fullmatch(r"/coder/(ouvrir/(editeur|terminal|finder|claude|github)|port/(\d{1,5})"
                                       r"|arreter/(\d{1,5}))", self.path):
                    if ou != "local" and not m[4]:  # ouvrir sur l'écran du Mac : rien à voir depuis ton téléphone
                        self._repondre(403)
                    else:  # (arrêter un serveur de dev, lui, marche aussi depuis ton téléphone)
                        ok, message = (coder.ouvrir(m[2]) if m[2] else coder.ouvrir_port(int(m[3])) if m[3]
                                       else coder.arreter(int(m[4])))
                        self._json({"ok": ok, "message": message})
                elif m := re.fullmatch(r"/repondre/(\d{1,12})/(oui|non)", self.path):
                    self._repondre(204 if chat.MESSAGERIE.repondre(int(m[1]), m[2] == "oui") else 410)
                elif (action := tableau.action(nom := self.path.removeprefix("/action/"))) is None:
                    self._repondre(404)
                elif ou != "local" and nom not in ACTIONS_DISTANTES and not nom.startswith("annuler-agent-"):
                    self._repondre(403)  # ouvrir un fichier sur l'écran du Mac : rien à voir depuis ton téléphone
                else:
                    action()
                    self._repondre(204)

        try:
            serveur = reglages.ServeurLocal(("127.0.0.1", port), Requete)
        except OSError as e:
            print(f"   ⚠️  Tableau de bord indisponible (port {port} : {e}). Change JERVIS_TABLEAU_PORT.", flush=True)
            return False
        serveur.daemon_threads = True
        self.port = port
        threading.Thread(target=serveur.serve_forever, daemon=True, name="jervis-tableau").start()
        _actif = self
        return True

    def ouvrir(self, page: str = "") -> bool:
        """Dans son app (Steve.app, outils/construire_steve.sh) si elle est installée, sinon dans une fenêtre sans
        barre d'adresse si Chrome est là, sinon dans le navigateur par défaut. `page` : « reglages » pour la page
        Réglages."""
        if self.port is None:
            return False
        adresse = self.adresse + page
        if not page and _ouvrir_app():
            return True
        if Path("/Applications/Google Chrome.app").exists():
            subprocess.Popen(["open", "-na", "Google Chrome", "--args", f"--app={adresse}"])
        else:
            subprocess.Popen(["open", adresse])
        return True


def _souvenirs() -> dict[str, int]:
    """Combien de choses il sait sur toi, et combien de fois vous vous êtes parlé aujourd'hui."""
    from . import outils

    def lignes(chemin: Path) -> list[str]:
        try:
            return chemin.read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
    jour = f'"quand": "{dt.date.today():%Y-%m-%d}'
    return {"faits": sum(l.startswith("- ") for l in lignes(outils.MEMOIRE)),
            "echanges_du_jour": sum(jour in l for l in lignes(outils.JOURNAL))}


APP_ID = "local.jervis.steve"  # l'app du tableau de bord, si tu l'as fabriquée


def _ouvrir_app() -> bool:
    """Ouvre (ou montre) Steve.app. Faux si elle n'est pas installée : macOS ne la trouve pas."""
    try:
        return subprocess.run(["open", "-b", APP_ID], capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


SOURCE_FENETRE = config.DOSSIER / "outils" / "fenetre_agent.swift"
# Fabriquée à la première ouverture, dans outils/ (son code, protégé) : elle tourne hors cage
APP_FENETRE = config.DOSSIER / "outils" / "compile" / "Fenetre agent.app"
ID_FENETRE = "local.jervis.fenetre"


def construire_fenetre(source: Path = SOURCE_FENETRE, app: Path = APP_FENETRE) -> Path | None:
    """La petite app de la fenêtre flottante (outils/fenetre_agent.swift), compilée une fois puis à chaque
    changement de sa source. None : pas de swiftc, ou la compilation a raté (la fenêtre s'ouvre alors dans Chrome)."""
    binaire = app / "Contents" / "MacOS" / "fenetre"
    try:
        if binaire.exists() and binaire.stat().st_mtime >= source.stat().st_mtime:
            return app
        if not source.exists() or shutil.which("swiftc") is None:
            return None
        binaire.parent.mkdir(parents=True, exist_ok=True)
        fait = subprocess.run(["swiftc", "-O", "-target", f"{os.uname().machine}-apple-macos13.0", "-framework", "AppKit",
                               "-framework", "WebKit", "-o", str(binaire), str(source)], capture_output=True, timeout=300)
        if fait.returncode != 0:
            print(f"   ⚠️  Fenêtre flottante : la compilation a raté ({fait.stderr.decode(errors='replace')[-300:]})",
                  flush=True)
            return None
        (app / "Contents" / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleIdentifier": ID_FENETRE, "CFBundleExecutable": "fenetre", "CFBundleName": f"{config.PRENOM} agent",
            "CFBundleDisplayName": f"{config.PRENOM} agent", "CFBundlePackageType": "APPL", "CFBundleVersion": "1",
            "LSMinimumSystemVersion": "13.0", "LSUIElement": True,  # discrète : ni Dock ni ⌘Tab
            "NSHighResolutionCapable": True, "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}))
        subprocess.run(["codesign", "--force", "--sign", "-", str(app)], capture_output=True, timeout=60)
        return app
    except (OSError, subprocess.SubprocessError):
        return None


_actif: Tableau | None = None  # le tableau en service (mode barre des menus), pour l'outil vocal


def ouvrir() -> bool:
    return _actif is not None and _actif.ouvrir()


def ouvrir_fenetre(numero: int | None = None) -> str:
    """Pour l'outil vocal : la fenêtre flottante d'un agent. Vide si le tableau ne tourne pas."""
    return _actif.ouvrir_fenetre(numero) if _actif is not None else ""
