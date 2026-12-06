"""Les limites des sites (les recherches LinkedIn comptées chaque mois, un quota d'API, des invitations par
semaine) : il ne les dépasse pas, il s'en souvient.

Quand un site lui dit « vous avez atteint votre limite », noter_limite la range dans espace/limites_sites.json (le site,
le genre, jusqu'à quand) : ses consignes la lui rappellent jusqu'à la date, à lui comme à ses agents, pour qu'aucun
ne s'y cogne de nouveau, et il prend une autre voie honnête (la recherche web, les pages publiques, une API du
catalogue) ou attend la date. Jamais de faux compte, du compte d'un autre, d'adresse IP changée ni d'outil pour
contourner : c'est contre les règles du site, et c'est ton compte qui serait banni.

Rien de libre dans ce fichier : un domaine vérifié, un genre d'une liste, une date. Ce qui y serait glissé à la
main (un agent qui aurait lu une page piégée) est relu de la même façon avant d'arriver dans ses consignes.
"""

from __future__ import annotations

import calendar
import json
import re
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from claude_agent_sdk import tool

from . import config

# Pas « limites.json » : c'est le fichier de compteur.py (la part utilisée de ton abonnement Claude, un autre format).
# Les deux écrivaient au même endroit : une limite de site notée, et Steve plantait à chaque réponse.
FICHIER: Path = config.ESPACE / "limites_sites.json"
JOURS_MAX = 62   # deux mois au plus : une limite oubliée ne bloque pas pour toujours
GENRES = {"recherche": "les recherches", "profils": "les profils consultés", "messages": "les messages",
          "invitations": "les invitations", "api": "les appels d'API", "telechargements": "les téléchargements",
          "autre": "l'usage"}


def _texte(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}]}


def _erreur(t: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": t}], "is_error": True}


def _site(brut: Any) -> str | None:
    from .comptes import domaine
    site = domaine(brut)
    return site if site and not site.startswith("xn--") and ".xn--" not in site else None


def date_de(brut: Any, aujourd_hui: date | None = None) -> date | None:
    """« 31/12/2026 », « 2026-12-31 », « demain », « semaine » (dans 7 jours), « fin_du_mois » → la date (incluse)
    jusqu'à laquelle le site bloque. None si illisible, passée ou à plus de JOURS_MAX jours."""
    jour = aujourd_hui or date.today()
    texte = str(brut or "").strip().lower().replace(" ", "_").replace("'", "_")
    fin = None
    if texte == "demain":
        fin = jour + timedelta(days=1)
    elif texte in {"semaine", "une_semaine", "7_jours"}:
        fin = jour + timedelta(days=7)
    elif texte in {"fin_du_mois", "fin_de_mois", "mois"}:
        fin = jour.replace(day=calendar.monthrange(jour.year, jour.month)[1])
    elif m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", texte):
        fin = _ou_rien(int(m[3]), int(m[2]), int(m[1]))
    elif m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", texte):
        fin = _ou_rien(int(m[1]), int(m[2]), int(m[3]))
    if fin is None or fin < jour or (fin - jour).days > JOURS_MAX:
        return None
    return fin


def _ou_rien(a: int, m: int, j: int) -> date | None:
    try:
        return date(a, m, j)
    except ValueError:
        return None


def _lire() -> list[dict[str, str]]:
    try:
        donnees = json.loads(FICHIER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return donnees if isinstance(donnees, list) else []


def actives(aujourd_hui: date | None = None) -> list[tuple[str, str, date]]:
    """Les limites encore en cours (site, genre, jusqu'au), relues une par une : rien d'autre n'en sort."""
    jour = aujourd_hui or date.today()
    vues: dict[tuple[str, str], date] = {}
    for ligne in _lire():
        if not isinstance(ligne, dict):
            continue
        site, genre = _site(ligne.get("site")), str(ligne.get("genre") or "")
        try:
            fin = date.fromisoformat(str(ligne.get("jusqu_au") or ""))
        except ValueError:
            continue
        if site and genre in GENRES and jour <= fin and (fin - jour).days <= JOURS_MAX:
            vues[(site, genre)] = max(fin, vues.get((site, genre), fin))
    return sorted((s, g, f) for (s, g), f in vues.items())


def noter(site: Any, genre: Any, jusqu_au: Any, aujourd_hui: date | None = None) -> str:
    """Range (ou lève, avec jusqu_au = « leve ») une limite. Rend ce qui a été fait, ou pourquoi c'est refusé."""
    s, g = _site(site), str(genre or "").strip().lower()
    if not s:
        return "Refusé : `site` = le domaine du site (« linkedin.com »)."
    if g not in GENRES:
        return f"Refusé : `genre` = {', '.join(sorted(GENRES))}."
    garder = [(si, ge, f) for si, ge, f in actives(aujourd_hui) if (si, ge) != (s, g)]
    if str(jusqu_au or "").strip().lower() in {"leve", "levé", "levee", "levée", "fini", "aucune"}:
        _ecrire(garder)
        return f"Plus de limite notée pour {GENRES[g]} sur {s}."
    fin = date_de(jusqu_au, aujourd_hui)
    if fin is None:
        return (f"Refusé : `jusqu_au` = une date dans les {JOURS_MAX} jours (JJ/MM/AAAA), « demain », « semaine », "
                "« fin_du_mois », ou « leve » pour l'enlever.")
    _ecrire([*garder, (s, g, fin)])
    return f"Noté : {GENRES[g]} sur {s} sont limitées jusqu'au {fin:%d/%m/%Y} inclus."


def _ecrire(lignes: list[tuple[str, str, date]]) -> None:
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    FICHIER.write_text(json.dumps([{"site": s, "genre": g, "jusqu_au": f.isoformat()} for s, g, f in lignes],
                                  ensure_ascii=False, indent=1), encoding="utf-8")


CONSIGNE = """
Les limites des sites (recherches LinkedIn comptées chaque mois, quota d'une API, invitations par semaine) : tu ne
les dépasses pas et tu ne les contournes pas. Quand un site te dit que la limite est atteinte : noter_limite (le
site, le genre, jusqu'à quand), arrête d'insister, et prends une voie honnête : WebSearch (« site:linkedin.com/in
mots-clés » trouve des profils publics sans compter dans la limite), WebFetch des pages publiques, le site de
l'entreprise, GitHub, l'annuaire des entreprises, une API du catalogue (chercher_api) ; sinon dis-lui la date où
ça revient. Jamais de faux compte, du compte de quelqu'un d'autre, d'adresse IP changée, de VPN ni d'outil pour
contourner : c'est contre les règles du site et c'est son compte qui serait banni.
"""


def pour_consignes(aujourd_hui: date | None = None) -> str:
    """La consigne, et les limites en cours (relues, rien de libre) pour qu'aucun agent ne s'y cogne de nouveau."""
    lignes = [f"- {s} : {GENRES[g]}, jusqu'au {f:%d/%m/%Y} inclus" for s, g, f in actives(aujourd_hui)]
    if not lignes:
        return CONSIGNE
    return CONSIGNE + "Limites en cours (n'y touche pas avant la date) :\n" + "\n".join(lignes) + "\n"


@tool("noter_limite", "Un site te dit que tu as atteint sa limite (recherches LinkedIn du mois, quota d'API, "
      "invitations, messages) : note-la, pour que ni toi ni tes agents n'y retourniez avant la date. `site` = son "
      "domaine (« linkedin.com ») ; `genre` = recherche, profils, messages, invitations, api, telechargements ou "
      "autre ; `jusqu_au` = la date où elle revient si le site la donne (JJ/MM/AAAA), sinon « demain », "
      "« semaine » ou « fin_du_mois » ; « leve » pour l'enlever.",
      {"type": "object",
       "properties": {"site": {"type": "string"}, "genre": {"type": "string", "enum": sorted(GENRES)},
                      "jusqu_au": {"type": "string"}},
       "required": ["site", "genre", "jusqu_au"]})
async def noter_limite(args: dict[str, Any]) -> dict[str, Any]:
    fait = noter(args.get("site"), args.get("genre"), args.get("jusqu_au"))
    return _erreur(fait) if fait.startswith("Refusé") else _texte(fait)

