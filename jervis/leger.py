"""Ses agents de fond partent léger : le même agent, sans relire à chaque étape ce qui ne sert pas à sa tâche.

Un agent relit tout son départ (consignes, mémoire, description de chaque outil) à chaque étape : c'était plus de la
moitié de ce que ton forfait dépensait. Deux choses changent, rien n'est perdu :

- les outils : ceux qui servent tout le temps restent sous la main (SOUS_LA_MAIN), les autres n'arrivent que par leur
  nom, et il les charge d'un ToolSearch quand il en a besoin ;
- la mémoire : qui tu es, tes proches, tes habitudes, tes règles 📌 et tout ce qui dit « jamais » ou « toujours » restent
  en entier. Le reste (ton travail, les leçons ordinaires, les recettes) est trié : ce qui touche à sa tâche d'abord, dans
  la limite d'AGENTS_MEMOIRE caractères. Il retrouve le reste avec chercher_partout.

Steve, lui, garde tout : c'est à lui que tu parles. JERVIS_AGENTS_LEGERS=non rend tout à ses agents. Tes fichiers
(memoire.md, lecons.md) ne sont que lus.
"""

from __future__ import annotations

import copy
import math
import re
from collections import Counter
from typing import Any, Iterable

import claude_agent_sdk

from . import comptes, config, lecons, outils, recherche, savoir_faire

# Relevé sur trois semaines de vraies tâches : ce que ses agents prennent sans arrêt, ou qui les arrête à temps.
SOUS_LA_MAIN = frozenset({
    "chercher_savoir_faire", "chercher_souvenirs", "chercher_partout", "lister_publications", "demander_accord",
    "attendre_validation", "signaler_captcha", "appeler_api", "chercher_api", "chercher_alternative_gratuite",
    "lire_document", "lire_page", "regarder_ecran", "lister_rappels", "chercher_code_recu"})
_MARQUE = "_jervis_a_la_demande"

# Ces rubriques de sa mémoire se trient ; les autres (toi, tes proches, tes habitudes, tes lieux) restent entières.
_TRIEES = ("Travail", "Autre", outils.PERIME)
_REGLE = re.compile(r"\b(?:jamais|toujours|interdit\w*|surtout pas|attention)\b", re.IGNORECASE)
_PUBLIER = re.compile(r"publi|annuaire|inscri|compte|lanc|post|r[ée]f[ée]renc|promo|conna[iî]tre|visib|launch|soumet|"
                      r"backlink|seo|communaut|r[ée]seau|linkedin|reddit|product hunt|forum|marketing", re.IGNORECASE)


# --- Les outils --------------------------------------------------------------------------------------------------
def _brancher() -> bool:
    """Apprend au SDK à dire à Claude Code qu'un outil n'est pas à charger d'office (_meta anthropic/alwaysLoad). Il
    n'a pas de réglage pour ça : on complète sa fonction interne. Si une mise à jour la retire, rien ne casse : tous
    les outils sont chargés, comme avant."""
    origine = getattr(claude_agent_sdk, "_build_meta", None)
    if not callable(origine):
        return False
    if getattr(origine, _MARQUE, False):
        return True

    def meta(outil: Any) -> dict[str, Any] | None:
        m = origine(outil)
        return {**(m or {}), "anthropic/alwaysLoad": False} if getattr(outil, _MARQUE, False) else m

    setattr(meta, _MARQUE, True)
    claude_agent_sdk._build_meta = meta
    return True


def serveur(en_plus: Iterable[Any] = ()) -> Any:
    """Ses outils maison pour un agent : ceux de SOUS_LA_MAIN et `en_plus` (les siens) chargés, les autres par leur nom."""
    if not config.AGENTS_LEGERS or not _brancher():
        return outils.serveur_jervis(list(en_plus))
    liste = list(en_plus)
    for o in outils.OUTILS:
        if o.name not in SOUS_LA_MAIN:
            o = copy.copy(o)   # une copie : ceux de Steve restent tous sous la main
            setattr(o, _MARQUE, True)
        liste.append(o)
    return claude_agent_sdk.create_sdk_mcp_server(name=outils.NOM_SERVEUR, tools=liste)


def a_la_demande() -> set[str]:
    """Les serveurs entiers qu'il ne charge qu'au besoin : son navigateur et les apps du Mac."""
    return {outils.NOM_MAC, outils.NOM_NAVIGATEUR} if config.AGENTS_LEGERS else set()


def consigne() -> str:
    """Comment travailler en peu d'étapes, et prendre d'un coup les outils qui ne sont pas chargés."""
    if not config.AGENTS_LEGERS:
        return ""
    nav, mac = f"mcp__{outils.NOM_NAVIGATEUR}__browser_", f"mcp__{outils.NOM_MAC}__"
    return ("Tes outils non chargés n'apparaissent que par leur nom : tu les as quand même. Charge en UNE fois tous ceux "
            f"qu'il te faut, avec ToolSearch. Le navigateur : « select:{nav}navigate,{nav}snapshot,{nav}click,{nav}type,"
            f"{nav}evaluate,{nav}run_code_unsafe ». Les apps du Mac : « select:{mac}see,{mac}click,{mac}type ». Ne dis jamais "
            "qu'un outil te manque sans l'avoir cherché là.\n"
            "Chaque étape relit toute la conversation : regroupe. Plusieurs lectures ou recherches indépendantes partent "
            "dans le même message ; plusieurs commandes qui se suivent, dans un seul Bash ; ne relis pas ce que tu as "
            "déjà sous les yeux. Vérifier le résultat, en revanche, tu le fais toujours.\n")


# --- La mémoire --------------------------------------------------------------------------------------------------
def trier(lignes: list[str], sujet: str, place: int) -> set[int]:
    """Les lignes qui parlent du sujet (leurs numéros), les plus proches d'abord, jusqu'à `place` caractères. Un mot
    rare compte plus qu'un mot qui est partout."""
    voulus = recherche.mots_utiles(sujet)
    mots = [recherche.mots_utiles(l) & voulus for l in lignes]
    vus = Counter(m for ligne in mots for m in ligne)
    notes = [(sum(math.log(1 + len(lignes) / vus[m]) for m in ligne), i) for i, ligne in enumerate(mots) if ligne]
    gardees: set[int] = set()
    for _, i in sorted(notes, key=lambda n: (-n[0], -n[1])):   # à égalité, la plus récente (en bas du fichier)
        if len(lignes[i]) <= place:
            gardees.add(i)
            place -= len(lignes[i])
    return gardees


def _garder(lignes: list[str], toujours: Iterable[bool], sujet: str, place: int) -> list[str]:
    """Celles qui restent quoi qu'il arrive, plus celles qui touchent au sujet, dans l'ordre du fichier."""
    fixes = list(toujours)
    libres = [i for i, fixe in enumerate(fixes) if not fixe]
    choisies = {libres[k] for k in trier([lignes[i] for i in libres], sujet, place)}
    return [l for i, l in enumerate(lignes) if fixes[i] or i in choisies]


def souvenirs(sujet: str, texte: str, place: int) -> str:
    """Sa mémoire (« ## Rubrique », puis une ligne par fait), triée pour ce sujet."""
    rubrique, lignes, fixes = "", [], []
    for l in texte.splitlines():
        titre = l.startswith("## ")
        rubrique = l[3:].strip() if titre else rubrique
        lignes.append(l)
        fixes.append(titre or rubrique not in _TRIEES or (rubrique != outils.PERIME and bool(_REGLE.search(l))))
    gardees = _garder(lignes, fixes, sujet, place)
    # Un titre dont plus rien ne suit ne sert à rien.
    return "\n".join(l for i, l in enumerate(gardees)
                     if not l.startswith("## ") or (i + 1 < len(gardees) and not gardees[i + 1].startswith("## ")))


def pour_agent(sujet: str) -> str:
    """Ce qu'un agent sait de toi, pour ce sujet (son titre et son brief). Pas encore masqué : l'appelant s'en charge."""
    from . import brain   # brain importe beaucoup de monde : on ne le charge qu'ici
    tout = outils.lire_memoire()
    if not config.AGENTS_LEGERS or config.AGENTS_MEMOIRE <= 0 or not recherche.mots_utiles(sujet):
        return f"Ce que {config.PRENOM} sait de lui :\n{tout or '(rien)'}\n{brain.documents()}{brain.carnet()}"
    lignes = lecons.lire_lecons().splitlines()
    gardees = _garder(lignes, [lecons.permanente(l) or bool(_REGLE.search(l)) for l in lignes], sujet,
                      config.AGENTS_MEMOIRE // 2)
    publie = comptes.publie()
    if publie and not _PUBLIER.search(sujet):
        publie = "\nAvant de publier ou d'inscrire un de ses projets quelque part, regarde lister_publications.\n"
    carnet = brain.carnet("\n".join(gardees), savoir_faire.pour_consignes(sujet), publie)
    return (f"Ce que {config.PRENOM} sait de lui, trié pour ta tâche (le reste de sa mémoire, de ses leçons et de vos "
            f"conversations se retrouve avec chercher_partout ; un doute sur lui ou ses projets, cherche avant de "
            f"supposer) :\n{souvenirs(sujet, tout, config.AGENTS_MEMOIRE // 2) or '(rien)'}\n{brain.documents()}{carnet}")
