"""Lire une page web sur le Mac : son texte principal, en Markdown, sans menus ni pubs ni scripts.

WebFetch fait relire chaque page par un autre modèle, qui n'en rend qu'un résumé. Ici, rien de tel : la page est
téléchargée et nettoyée sur le Mac (BeautifulSoup, lxml et markdownify, trois bibliothèques libres), et Claude lit le
texte exact, à partir de l'endroit qu'il veut. Mêmes garde-fous que pour les API (apis.py) : seulement Internet,
jamais le Mac ni ton réseau, chaque redirection vérifiée, et ce qui est lu reste le texte de quelqu'un d'autre.

Une page qui ne s'écrit qu'avec JavaScript, ou qui refuse les programmes, n'a rien à lire ici : il te le dit, et
passe par un navigateur.
"""

from __future__ import annotations

import asyncio
import re
import warnings
from typing import Any
from urllib.parse import urljoin

import httpx
from claude_agent_sdk import tool

from . import apis, config
from .infos import DU_DEHORS, _entier, _erreur, _texte

OCTETS_MAX = 4_000_000
PEU = 200   # moins de caractères que ça : la page s'écrit sans doute avec JavaScript
_JETES = ["script", "style", "noscript", "template", "svg", "iframe", "form", "button", "nav", "footer", "aside",
          "dialog", "canvas", "video", "audio"]
_CACHES = "[hidden], [aria-hidden=true], [role=navigation], [role=banner], [role=contentinfo], [role=dialog]"


def en_markdown(corps: bytes, type_: str, url: str = "", liens: bool = False) -> str:
    """Le texte principal d'une page HTML : son <article> ou son <main> s'il tient l'essentiel, sinon toute la page
    sans ses menus. Sans les adresses des liens, sauf `liens` : elles coûtent souvent plus que le texte."""
    from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
    from markdownify import markdownify

    jeu = re.search(r"charset=[\"']?([\w-]+)", type_)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
        soupe = BeautifulSoup(corps, "lxml", from_encoding=jeu.group(1) if jeu else None)
    titre = " ".join(soupe.title.get_text().split()) if soupe.title else ""
    for balise in soupe.find_all(_JETES):
        balise.decompose()
    for balise in soupe.select(_CACHES):
        if balise.name not in ("html", "body", "main", "article") and not balise.decomposed:
            balise.decompose()
    for liste in [] if liens else soupe.find_all(["ul", "ol"]):   # des dizaines de petits liens : un menu (les langues…)
        noms = [a.get_text(strip=True) for a in liste.find_all("a")] if not liste.decomposed else []
        if len(noms) >= 10 and sum(map(len, noms)) <= 15 * len(noms) and \
                sum(map(len, noms)) >= 0.9 * len(liste.get_text(strip=True)):
            liste.decompose()
    page = soupe.body or soupe

    def taille(bloc: Any) -> int:
        return len(bloc.get_text(" ", strip=True))
    blocs = page.select("article, main, [role=main]")
    coeur = max(blocs, key=taille, default=None)
    if coeur is None or taille(coeur) < max(PEU, taille(page) * 0.4):
        coeur = page
        for balise in page.find_all("header"):
            balise.decompose()
    if liens:
        for a in coeur.find_all("a", href=True):
            a["href"] = urljoin(url, str(a["href"]))
    texte = markdownify(str(coeur), heading_style="ATX", bullets="-", strip=["img"] if liens else ["img", "a"],
                        escape_asterisks=False, escape_underscores=False, escape_misc=False)
    # (pas de re.sub(r"[ \t]+\n") : sur une longue suite d'espaces, son temps va au carré)
    texte = "\n".join(ligne.rstrip(" \t") for ligne in texte.split("\n"))
    texte = re.sub(r"\n{3,}", "\n\n", texte).strip()
    return f"# {titre}\n\n{texte}" if titre and titre not in texte[:300] else texte


@tool("lire_page",
      "Lit une page web publique (article, doc, README, blog) et te donne son texte exact en Markdown, sans menus ni "
      "pubs : gratuit et rapide, à prendre avant WebFetch. `debut` pour la suite d'une longue page, `liens` = vrai "
      "pour voir aussi les adresses des liens. Pas pour une page où il faut être connecté, ni qui ne s'affiche "
      "qu'avec JavaScript (ton navigateur), ni pour un PDF (lire_document).",
      {"type": "object",
       "properties": {"url": {"type": "string"}, "debut": {"type": "integer"}, "liens": {"type": "boolean"}},
       "required": ["url"]})
async def lire_page(args: dict[str, Any]) -> dict[str, Any]:
    url = str(args.get("url") or "").strip()
    if url and "://" not in url:
        url = "https://" + url
    liens = args.get("liens") is True
    debut = _entier(args.get("debut"), 0, 0, OCTETS_MAX)
    cle = f"page:{int(liens)}:{url}"
    if gardee := apis._de_memoire(cle):
        return _tranche(gardee[1], debut)
    try:
        # Les octets tels quels (latin-1 les garde tous) : c'est BeautifulSoup qui trouve l'encodage de la page.
        code, brut, type_ = await apis.appeler(url, lisible=lambda corps, _t: corps.decode("latin-1"), octets=OCTETS_MAX)
    except apis.Interdit as e:
        return _erreur(f"Refusé : {e}")
    except httpx.TimeoutException:
        return _erreur(f"La page n'a pas répondu en {config.INFOS_DELAI_S:g} secondes.")
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        return _erreur(f"La page est injoignable ({type(e).__name__}).")
    if code >= 400:
        return _erreur(f"La page a répondu {code}." + (
            " Le site refuse les programmes ou veut qu'on soit connecté : passe par un navigateur."
            if code in (401, 403, 429) else ""))
    corps = brut.encode("latin-1")
    if "html" in type_ or not type_ and b"<html" in corps[:2000].lower():
        try:
            texte = await asyncio.to_thread(en_markdown, corps, type_, url, liens)
        except Exception as e:   # une page tordue (imbriquée sur des milliers de niveaux…)
            return _erreur(f"Je n'arrive pas à mettre cette page en texte ({type(e).__name__}) : essaie WebFetch.")
        if len(texte) < PEU:
            return _texte(f"{texte}\n(Presque rien à lire : cette page s'affiche sans doute avec JavaScript, ouvre-la "
                          f"dans un navigateur.)\n{DU_DEHORS}")
    else:
        texte = apis._lisible(corps, type_)
    apis._garder(cle, texte)
    return _tranche(texte, debut)


def _tranche(texte: str, debut: int) -> dict[str, Any]:
    if debut and debut >= len(texte):
        return _erreur(f"La page s'arrête au caractère {len(texte)}.")
    morceau = texte[debut:debut + config.LECTURE_MAX]
    if (reste := len(texte) - debut - len(morceau)) > 0:
        morceau += f"\n[… {reste} caractères de plus : lire_page avec debut={debut + len(morceau)}]"
    return _texte(f"{morceau}\n{DU_DEHORS}")


OUTILS_PAGES = [lire_page]
