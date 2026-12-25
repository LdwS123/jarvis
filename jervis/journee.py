"""« Ma journée » sur le tableau de bord : d'un coup d'œil, sans attendre Claude.

Tout ce qui se lit sur le Mac, vite et sans rien envoyer à Claude : tes rappels (l'app Rappels), les rendez-vous
de l'heure qui vient (déjà relevés dans ton agenda par ses agents de fond, espace/reunions_a_venir.json), la
batterie, « Rester éveillé ». Plus la météo de ta ville (Open-Meteo, gratuit, sans compte : seul le nom de ta ville
sort du Mac, et seulement si tu l'as donnée). Le point complet (agenda entier, mails) reste à Steve, par Claude.

Chaque morceau est gardé un moment (CACHE_RAPPELS_S, CACHE_METEO_S) et lu en parallèle : la page s'ouvre tout de
suite, ce qui n'est pas encore prêt arrive une seconde après. Les commandes passent par SORTIE et le web par
TELECHARGER, remplaçables dans les tests.
"""

from __future__ import annotations

import json
import re
import subprocess
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor, wait
from datetime import datetime, timedelta
from typing import Any, Callable

from . import config, eveil

FICHIER = config.ESPACE / "journee.json"                 # {"ville": …, "nom": …, "lat": …, "lon": …}
REUNIONS = config.ESPACE / "reunions_a_venir.json"        # écrit par fond.py (le relevé de l'agenda)
GEOCODAGE = "https://geocoding-api.open-meteo.com/v1/search"
PREVISIONS = "https://api.open-meteo.com/v1/forecast"
CACHE_RAPPELS_S = 60       # tes rappels relus au plus une fois par minute
CACHE_METEO_S = 15 * 60    # la météo, au plus tous les quarts d'heure
ATTENTE_S = 2.5            # la page n'attend pas plus : ce qui n'est pas prêt arrive au passage suivant
RAPPELS_MAX = 12
VILLE_MAX = 80

_verrou = threading.Lock()
_caches: dict[str, tuple[float, Any]] = {}
_en_cours: dict[str, Future] = {}
_ouvriers = ThreadPoolExecutor(max_workers=4, thread_name_prefix="jervis-journee")


def _sortie(*commande: str, delai: float = 12) -> str:
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=delai, env=eveil._UTF8).stdout
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        return ""


def _telecharger(url: str, params: dict[str, Any]) -> Any:
    import httpx
    with httpx.Client(timeout=6, headers={"User-Agent": "Jervis/1.0"}) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        return r.json()


SORTIE, TELECHARGER = _sortie, _telecharger


# --- Tes rappels (l'app Rappels) -------------------------------------------------------------------------
# Les noms et les dates d'un seul coup (bien plus rapide qu'un rappel à la fois). Rappels n'était pas ouvert ?
# Il n'est ouvert que si tu cliques sur Actualiser, puis refermé, même quand il a répondu trop tard : rien ne
# s'ouvre tout seul et rien ne reste dans ton Dock.
_SCRIPT_RAPPELS = """
set etaitOuvert to application "Reminders" is running
if not etaitOuvert and not OUVRIR then return "FERME"
set lu to false
try
  with timeout of 9 seconds
    tell application "Reminders"
      set noms to name of every reminder whose completed is false
      set echeances to due date of every reminder whose completed is false
    end tell
  end timeout
  set lu to true
end try
if not etaitOuvert then tell application "Reminders" to quit
if not lu then return ""
set sortie to ""
repeat with i from 1 to count of noms
  set d to item i of echeances
  set q to "-"
  if d is not missing value then
    set q to ((year of d) as string) & "-" & ((month of d as integer) as string) & "-" & ((day of d) as string) & "-" & ((hours of d) as string) & "-" & ((minutes of d) as string)
  end if
  set sortie to sortie & q & tab & (item i of noms) & linefeed
end repeat
return sortie & "FIN"
"""


def lire_rappels(texte: str, maintenant: datetime) -> dict[str, Any]:
    """Les lignes « a-m-j-h-min<tab>titre » de l'AppleScript, triées : en retard, aujourd'hui (par heure), sans
    date, puis les deux jours qui viennent. {"rappels": [...] (RAPPELS_MAX au plus), "total": n}."""
    rangs = {"retard": 0, "aujourdhui": 1, "libre": 2, "bientot": 3}
    rappels = []
    for ligne in texte.splitlines():
        quand, _, titre = ligne.partition("\t")
        titre = " ".join(titre.split())[:140]
        if not titre:
            continue
        moment = None
        if m := re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})-(\d{1,2})-(\d{1,2})", quand.strip()):
            try:
                moment = datetime(*map(int, m.groups()))
            except ValueError:
                moment = None
        if moment is None:
            etat = "libre"
        elif moment < maintenant:
            etat = "retard"
        elif moment.date() == maintenant.date():
            etat = "aujourdhui"
        elif moment.date() <= maintenant.date() + timedelta(days=2):
            etat = "bientot"
        else:
            continue  # plus tard : ce n'est pas ta journée
        rappels.append({"titre": titre, "etat": etat, "quand": moment.strftime("%Y-%m-%d %H:%M") if moment else None})
    rappels.sort(key=lambda r: (rangs[r["etat"]], r["quand"] or ""))
    return {"rappels": rappels[:RAPPELS_MAX], "total": len(rappels)}


def rappels(ouvrir: bool = False) -> dict[str, Any] | None:
    """None si Rappels n'a pas répondu (pas autorisé, trop lent) : la page le dit, au lieu de « aucun rappel ».
    L'app est fermée et `ouvrir` est faux : "ferme" est vrai, avec ce qu'il avait lu aujourd'hui (« lu » : l'heure)."""
    texte = SORTIE("osascript", "-e", _SCRIPT_RAPPELS.replace("OUVRIR", "true" if ouvrir else "false")).rstrip("\n")
    if texte == "FERME":
        with _verrou:
            avant = _caches.get("rappels")
        if avant and str(avant[1].get("lu", "")).startswith(f"{datetime.now():%Y-%m-%d}"):
            return {**avant[1], "ferme": True}
        return {"rappels": [], "total": 0, "ferme": True}
    if not texte.endswith("FIN"):
        return None
    maintenant = datetime.now()
    return {**lire_rappels(texte.removesuffix("FIN"), maintenant), "lu": f"{maintenant:%Y-%m-%d %H:%M}"}


# --- Les rendez-vous de l'heure qui vient (relevés par ses agents de fond) --------------------------------

def reunions(maintenant: datetime | None = None) -> dict[str, Any]:
    maintenant = maintenant or datetime.now()
    try:
        etat = json.loads(REUNIONS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    etat = etat if isinstance(etat, dict) else {}
    liste = []
    for e in etat.get("evenements") or []:
        if not isinstance(e, dict):
            continue
        try:
            moment = datetime.strptime(str(e.get("debut"))[:16], "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        if moment.date() == maintenant.date() and moment >= maintenant - timedelta(minutes=60):
            liste.append({"debut": f"{moment:%Y-%m-%d %H:%M}", "titre": " ".join(str(e.get("titre") or "Réunion").split())[:120],
                          "avec": len([p for p in e.get("participants") or [] if str(p).strip()])})
    releve = etat.get("releve") if isinstance(etat.get("releve"), str) else None
    return {"evenements": sorted(liste, key=lambda e: e["debut"])[:8], "releve": releve,
            "toutes_les_min": config.RELEVE_AGENDA_MIN}


# --- Le Mac : la batterie -----------------------------------------------------------------------------------

def lire_batterie(texte: str) -> dict[str, Any] | None:
    """`pmset -g batt` → {"pourcent": 82, "secteur": True, "charge": True}. None sur un Mac sans batterie."""
    m = re.search(r"(\d{1,3})%;\s*([a-zA-Z ]+?);", texte)
    if not m:
        return None
    etat = m.group(2).strip().lower()
    return {"pourcent": min(100, int(m.group(1))), "secteur": "AC Power" in texte,
            "charge": etat in {"charging", "charged", "finishing charge"}}


def mac() -> dict[str, Any]:
    return {"batterie": lire_batterie(SORTIE("pmset", "-g", "batt", delai=4)), "eveil": eveil.etat()["eveille"]}


# --- La météo de ta ville (Open-Meteo) -------------------------------------------------------------------------

def ville() -> dict[str, Any]:
    try:
        d = json.loads(FICHIER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) and isinstance(d.get("lat"), (int, float)) and isinstance(d.get("lon"), (int, float)) else {}


def choisir_ville(nom: str) -> dict[str, Any] | None:
    """Cherche la ville (Open-Meteo) et la retient. None si on ne la trouve pas ; un nom vide l'oublie."""
    nom = " ".join(str(nom or "").split())[:VILLE_MAX]
    if not nom:
        FICHIER.unlink(missing_ok=True)
        with _verrou:
            _caches.pop("meteo", None)
        return {}
    try:
        trouves = (TELECHARGER(GEOCODAGE, {"name": nom, "language": "fr", "count": 1, "format": "json"}) or {}).get("results")
    except Exception:
        return None
    if not trouves or not isinstance(trouves[0], dict):
        return None
    t = trouves[0]
    try:
        d = {"ville": nom, "nom": str(t.get("name") or nom)[:VILLE_MAX], "lat": float(t["latitude"]), "lon": float(t["longitude"])}
    except (KeyError, TypeError, ValueError):
        return None
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    FICHIER.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    with _verrou:
        _caches.pop("meteo", None)
    return d


def lire_meteo(p: dict[str, Any], lieu: str) -> dict[str, Any]:
    """La réponse d'Open-Meteo, réduite à ce que la page affiche (les 12 heures qui viennent, le soleil)."""
    c, j, h = p["current"], p["daily"], p.get("hourly") or {}
    maintenant = str(c.get("time") or "")[:13]
    heures = []
    for i, t in enumerate(h.get("time") or []):
        if str(t)[:13] >= maintenant and len(heures) < 12:
            heures.append({"h": int(str(t)[11:13]), "t": round(float(h["temperature_2m"][i])),
                           "code": int(h["weather_code"][i]),
                           "pluie": int(h.get("precipitation_probability", [0] * (i + 1))[i] or 0)})
    return {"lieu": lieu, "t": round(float(c["temperature_2m"])), "ressenti": round(float(c["apparent_temperature"])),
            "code": int(c["weather_code"]), "vent": round(float(c["wind_speed_10m"])), "jour": bool(c.get("is_day", 1)),
            "min": round(float(j["temperature_2m_min"][0])), "max": round(float(j["temperature_2m_max"][0])),
            "pluie": int(j.get("precipitation_probability_max", [0])[0] or 0),
            "lever": str(j["sunrise"][0])[11:16], "coucher": str(j["sunset"][0])[11:16], "heures": heures}


def meteo() -> dict[str, Any] | None:
    v = ville()
    if not v:
        return {"sans_ville": True}
    try:
        p = TELECHARGER(PREVISIONS, {
            "latitude": v["lat"], "longitude": v["lon"], "timezone": "auto", "forecast_days": 2,
            "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m,is_day",
            "hourly": "temperature_2m,weather_code,precipitation_probability",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset"})
        return lire_meteo(p, str(v.get("nom") or v.get("ville") or ""))
    except Exception:
        return None


# --- Tout ensemble, en parallèle ----------------------------------------------------------------------------

_MORCEAUX: dict[str, tuple[Callable[[bool], Any], float]] = {   # (vrai : tu as cliqué sur Actualiser)
    "rappels": (lambda frais: rappels(ouvrir=frais), CACHE_RAPPELS_S),
    "meteo": (lambda _: meteo(), CACHE_METEO_S),
    "mac": (lambda _: mac(), 20),
}


def _lancer(nom: str, frais: bool = False) -> Future:
    with _verrou:
        if (f := _en_cours.get(nom)) is not None and not f.done():
            return f
        fonction, _ = _MORCEAUX[nom]

        def travail():
            valeur = fonction(frais)
            if valeur is not None:
                with _verrou:
                    _caches[nom] = (time.monotonic(), valeur)
            return valeur
        f = _en_cours[nom] = _ouvriers.submit(travail)
        return f


def journee(frais: bool = False, attente_s: float = ATTENTE_S) -> dict[str, Any]:
    """Pour la page : {"rappels", "meteo", "mac", "reunions", "attente": [morceaux pas encore prêts]}.
    `frais` : relit tout (le bouton Actualiser), sinon ce qui est encore frais vient du cache, sans attendre."""
    maintenant = time.monotonic()
    resultat: dict[str, Any] = {"reunions": reunions()}
    a_attendre: dict[str, Future] = {}
    for nom, (_, duree) in _MORCEAUX.items():
        with _verrou:
            garde = _caches.get(nom)
        if garde and not frais and maintenant - garde[0] < duree:
            resultat[nom] = garde[1]
        else:
            a_attendre[nom] = _lancer(nom, frais)
            resultat[nom] = garde[1] if garde else None   # l'ancien en attendant, s'il y en a un
    if a_attendre:
        wait(a_attendre.values(), timeout=attente_s)
    attente = []
    for nom, f in a_attendre.items():
        if f.done():
            try:
                if (v := f.result()) is not None:
                    resultat[nom] = v
            except Exception:
                pass
        else:
            attente.append(nom)
    resultat["attente"] = attente
    return resultat


def oublier() -> None:
    """Vide les caches (pour les tests)."""
    with _verrou:
        _caches.clear()
        _en_cours.clear()
