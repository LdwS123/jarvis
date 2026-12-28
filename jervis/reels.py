"""Ses reels : les packs relus avant de publier, où en est chacun, et la caption prête à coller.

Ses agents écrivent un « pack » par reel (un .md dans espace/ : mot-clé ManyChat, page de liens, textes à l'écran,
caption, DM), par dizaines. Une erreur s'y voit mal et coûte cher : un sixième hashtag, un mot-clé resté d'un ancien
reel, le même mot-clé pour deux pages (ManyChat enverrait le mauvais lien à tout le monde). Ces règles se vérifient
par du code : pas un token, et la même exigence au trentième pack qu'au premier.

- verifier_reels : ce qui cloche dans un pack ou un lot, et les mots-clés pris par deux reels ;
- mes_reels : ce qui est prêt, monté, posté, le prochain à sortir, et ceux qui ont le mieux marché ;
- noter_reel : « le 7 est posté », « il a fait 12 000 vues » ;
- copier_reel : la caption (ou le DM, le mot-clé, la page) dans le presse-papiers.

Les packs ne sont que lus. L'état de chacun est à part, dans espace/reels.json. Rien n'est vérifié en ligne ici.
"""

from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from claude_agent_sdk import tool

from . import config, eveil
from .lecons import _cle

DOSSIER: Path = config.ESPACE
FICHIER: Path = config.ESPACE / "reels.json"
ETATS = ("prêt", "monté", "posté")
CAPTION_MAX = 2200     # la limite d'Instagram, en caractères
TAILLE_MAX = 60_000    # un pack fait 2 à 6 Ko : au-delà, ce n'en est pas un
LISTE_MAX = 40         # lignes montrées au plus

_TITRE = re.compile(r"^(#{1,3}) +(.+?) *$")
_MOT_CLE = re.compile(r"mot-?cl[ée] manychat[^:\n]*:[*\s]*[\"“«]?\s*([A-Z][A-Z0-9]+)\b", re.IGNORECASE)
_MOT_CLE_TITRE = re.compile(r"^#.*\bmot-?cl[ée] ([A-Z][A-Z0-9]+)\b", re.MULTILINE)
_PAGE = re.compile(r"^[-*\s]*page\b[^:\n]*:[*\s]*(https?://[^\s)>]+)", re.IGNORECASE | re.MULTILINE)
_LIEN = re.compile(r"https?://[^\s)>\]]+")
_HASHTAG = re.compile(r"(?<![\w/&#])#(\w+)")
# « Comment MOTION », « Comment “MOTION” » : le mot-clé est en capitales ; « comment on this » n'en est pas un.
_APPEL = re.compile(r"\b[Cc]omment\s+(?P<ouvre>[\"“”«'‘]?)\s*(?P<mot>[A-Z][A-Z0-9]+)\b")
_IDENTIFIANT = re.compile(r"[\w./-]{1,80}")   # son nom revient dans les réponses : jamais une phrase
_IGNORES = {"node_modules", "save"}   # save/ : l'ancienne version d'un pack, gardée par un agent


@dataclass(frozen=True)
class Pack:
    id: str          # « lot21/reel07 » : son chemin dans espace/, sans .md
    titre: str
    mot_cle: str
    page: str
    caption: str
    dm: str
    ecran: str       # les textes à l'écran
    modifie: float

    @property
    def lot(self) -> str:
        return self.id.rpartition("/")[0]

    @property
    def numero(self) -> int | None:
        m = re.search(r"(\d+)$", self.id)
        return int(m[1]) if m else None


# --- Lire les packs ----------------------------------------------------------------------------------------------
def _sections(texte: str) -> list[tuple[int, str, str]]:
    """(niveau du titre, titre, contenu) de chaque partie. Un « # » dans un bloc ``` est du texte à coller, pas un titre."""
    parties: list[tuple[int, str, list[str]]] = [(0, "", [])]
    bloc = False
    for ligne in texte.splitlines():
        bloc ^= ligne.lstrip().startswith("```")
        if not bloc and (m := _TITRE.match(ligne)):
            parties.append((len(m[1]), m[2], []))
        else:
            parties[-1][2].append(ligne)
    return [(niveau, titre, "\n".join(lignes)) for niveau, titre, lignes in parties]


def _a_coller(contenu: str) -> str:
    """Le texte à coller : ce qui est entre ``` s'il y en a, sinon toute la partie."""
    m = re.search(r"^\s*```[^\n]*\n(.*?)^\s*```", contenu, re.DOTALL | re.MULTILINE)
    return (m[1] if m else contenu).strip()


def _partie(sections: list[tuple[int, str, str]], motif: str) -> str:
    # Pas un titre de niveau 1 : c'est celui du fichier, qui dit parfois « Caption et DM du reel… ».
    return next((_a_coller(c) for n, t, c in sections if n > 1 and re.match(motif, t, re.IGNORECASE)), "")


def lire_pack(chemin: Path) -> Pack | None:
    """Le pack de ce fichier, ou None si ce n'en est pas un (il faut au moins une caption et un mot-clé)."""
    try:
        etat = chemin.stat()
        if etat.st_size > TAILLE_MAX:
            return None
        texte = chemin.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    sections = _sections(texte)
    caption = _partie(sections, r"(?:caption|l[ée]gende)\b")
    declare = _MOT_CLE.search(texte)
    # Le mot-clé s'écrit en capitales : « mot-clé ManyChat : à donner par Steve » n'en est pas un.
    mot = declare[1] if declare and declare[1].isupper() else ""
    if not mot and (m := _MOT_CLE_TITRE.search(texte)):
        mot = m[1]
    if not caption or not (mot or declare or _APPEL.search(caption)):
        return None
    dm = _partie(sections, r"(?:message |prompt )?(?:dm|manychat)\b|message manychat")
    page = _PAGE.search(texte) or re.search(r"(https?://[^\s)>\]]+)", dm)
    titre = next((t for _, t, _ in sections if t), chemin.stem)
    return Pack(id=chemin.relative_to(DOSSIER).with_suffix("").as_posix(), titre=titre, mot_cle=mot,
                page=page[1].rstrip(".,;") if page else "", caption=caption, dm=dm,
                ecran=_partie(sections, r"textes? à l.écran"), modifie=etat.st_mtime)


def packs() -> list[Pack]:
    """Tous ses packs, à un ou deux dossiers de profondeur dans espace/ (lot21/reel07.md, lots/12/5.md)."""
    chemins = {c for motif in ("*/*.md", "*/*/*.md") for c in DOSSIER.glob(motif)
               if not any(p.startswith(".") or p in _IGNORES for p in c.relative_to(DOSSIER).parts)}
    return [p for c in sorted(chemins) if (p := lire_pack(c)) and _IDENTIFIANT.fullmatch(p.id)]


def dernier_lot(tous: list[Pack]) -> str:
    """Le lot (un dossier d'au moins deux packs) touché en dernier ; sans lot, le dossier du dernier pack."""
    par_lot: dict[str, list[Pack]] = defaultdict(list)
    for p in tous:
        par_lot[p.lot].append(p)
    if not par_lot:
        return ""
    lots = {l: ps for l, ps in par_lot.items() if len(ps) > 1} or par_lot
    return max(lots, key=lambda l: max(p.modifie for p in lots[l]))


def du_lot(tous: list[Pack], lot: str) -> tuple[list[Pack], str]:
    """(ses packs, son nom exact), du dernier lot si `lot` est vide. « 21 », « lot 21 » et « lot21 » se valent."""
    if not (voulu := str(lot or "").strip().strip("/")):
        nom = dernier_lot(tous)
        return [p for p in tous if p.lot == nom], nom
    noms = {p.lot for p in tous}
    serre = _cle(voulu).replace(" ", "")
    for forme in (lambda n: n == voulu, lambda n: _cle(n).replace(" ", "") == serre,
                  lambda n: serre.isdigit() and _cle(n).replace(" ", "") in (f"lot{serre}", f"lots{serre}")):
        if nom := next((n for n in sorted(noms) if forme(n)), None):
            return [p for p in tous if p.lot == nom], nom
    return [], ""


def trouver(quoi: str, lot: str = "", tous: list[Pack] | None = None) -> Pack | str:
    """Le reel dont il parle : « 7 », « reel 7 », « MOTION », « lot21/reel07 » ou des mots de son titre. Une phrase
    « Refusé… » s'il n'y en a aucun ou plusieurs : jamais un choix au hasard, il collerait la mauvaise caption."""
    tous = packs() if tous is None else tous
    quoi = " ".join(str(quoi or "").split())
    if exact := next((p for p in tous if p.id == quoi.removesuffix(".md")), None):
        return exact
    champ, nom = tous, ""
    numero = re.fullmatch(r"(?:le |reel |numéro |n° ?|#)*(\d{1,3})", quoi, re.IGNORECASE)
    if lot or numero:   # un numéro seul ne vaut que dans un lot : le sien, ou le dernier
        champ, nom = du_lot(tous, lot)
        if not champ:
            return "Refusé : je ne trouve pas ce lot (mes_reels sans lot donne le dernier)."
    if numero:
        trouves = [p for p in champ if p.numero == int(numero[1])]
    else:
        trouves = [p for p in champ if p.mot_cle and p.mot_cle == quoi.upper()]
        if not trouves and len(mots := set(_cle(quoi).split())) and len(_cle(quoi)) >= 4:
            trouves = [p for p in champ if mots <= set(_cle(p.titre).split())]
    if len(trouves) == 1:
        return trouves[0]
    if not trouves:
        return "Refusé : aucun reel ne correspond" + (f" dans {nom}" if nom else "") + "."
    return ("Refusé : plusieurs reels correspondent (" + ", ".join(p.id for p in trouves[:6])
            + "). Redis-le avec l'un de ces noms.")


# --- Vérifier ----------------------------------------------------------------------------------------------------
def _meme_page(a: str, b: str) -> bool:
    return a.rstrip("/").casefold() == b.rstrip("/").casefold()


def defauts(p: Pack) -> list[str]:
    """Ce qui cloche dans ce pack tout seul, le plus grave d'abord."""
    d = []
    if not p.mot_cle:
        d.append("pas de mot-clé ManyChat")
    appels = list(_APPEL.finditer(p.caption))
    if p.mot_cle:
        for ou, mots in (("la caption", appels), ("les textes à l'écran", _APPEL.finditer(p.ecran))):
            if autres := sorted({m["mot"] for m in mots} - {p.mot_cle}):
                d.append(f"{ou} : demande de commenter {', '.join(autres)} au lieu de {p.mot_cle}")
        ligne = p.caption.splitlines()[0]
        if not any(m["mot"] == p.mot_cle for m in _APPEL.finditer(ligne)):
            d.append(f"la première ligne de la caption ne dit pas « Comment {p.mot_cle} »")
    if any(m["ouvre"] for m in appels):
        d.append("mot-clé entre guillemets dans la caption")
    if p.page and p.dm and not any(_meme_page(l.rstrip(".,;"), p.page) for l in _LIEN.findall(p.dm)):
        d.append("le DM n'envoie pas vers la page du pack")
    if not p.dm:
        d.append("pas de DM ManyChat")
    if (n := len(_HASHTAG.findall(p.caption))) > config.REELS_HASHTAGS_MAX:
        d.append(f"{n} hashtags (au plus {config.REELS_HASHTAGS_MAX})")
    if len(p.caption) > CAPTION_MAX:
        d.append(f"caption de {len(p.caption)} caractères (Instagram en prend {CAPTION_MAX})")
    return d


def _hook(p: Pack) -> str:
    """Son titre pour comparer, sans « Reel 07 : »."""
    return _cle(re.sub(r"^reel\s*\d+\s*[:.-]\s*", "", p.titre, flags=re.IGNORECASE))


def conflits(choisis: list[Pack], tous: list[Pack]) -> list[str]:
    """Ce qui cloche entre deux reels : un mot-clé qui mène à deux pages, un hook déjà utilisé."""
    ids, lignes = {p.id for p in choisis}, []
    par_mot: dict[str, list[Pack]] = defaultdict(list)
    par_hook: dict[str, list[Pack]] = defaultdict(list)
    for p in tous:
        if p.mot_cle and p.page:
            par_mot[p.mot_cle].append(p)
        par_hook[_hook(p)].append(p)
    for mot, ps in sorted(par_mot.items()):
        if ids & {p.id for p in ps} and len({p.page.rstrip("/").casefold() for p in ps}) > 1:
            lignes.append(f"{mot} mène à des pages différentes : " + ", ".join(f"{p.id} ({p.page})" for p in ps))
    for hook, ps in sorted(par_hook.items()):
        # Le même mot-clé : deux fichiers du même reel (pack.md et caption_dm.md), pas un doublon.
        if hook and ids & {p.id for p in ps} and len({p.mot_cle for p in ps}) > 1:
            lignes.append("même titre : " + ", ".join(p.id for p in ps))
    return lignes


def verifier(reel: str = "", lot: str = "") -> str:
    """Le compte rendu d'un pack (`reel`) ou d'un lot (le dernier par défaut)."""
    tous = packs()
    if str(reel or "").strip():
        if isinstance(p := trouver(reel, lot, tous), str):
            return p
        choisis, nom = [p], p.id
    else:
        choisis, nom = du_lot(tous, lot)
        if not choisis:
            return "Refusé : je ne trouve pas ce lot." if tous else "Aucun pack de reel dans espace/."
    fautifs = [(p, d) for p in choisis if (d := defauts(p))]
    entre = conflits(choisis, tous)
    tete = f"{nom} : {len(choisis)} pack(s) relus, {len(choisis) - len(fautifs)} sans défaut."
    lignes = [f"- {p.id} ({p.mot_cle or 'sans mot-clé'}) : {' ; '.join(d)}" for p, d in fautifs]
    if len(lignes) > LISTE_MAX:
        lignes = [*lignes[:LISTE_MAX], f"- … et {len(fautifs) - LISTE_MAX} autres"]
    if entre:
        lignes += ["Entre deux reels :", *(f"- {l}" for l in entre)]
    return "\n".join([tete, *lignes, "Pas vérifié ici : que les pages s'ouvrent, et ce qui est réglé dans ManyChat."])


# --- Où en est chacun --------------------------------------------------------------------------------------------
def suivi() -> dict[str, dict[str, Any]]:
    """{id: {etat, date, poste_le, vues, commentaires}}. ValueError si le fichier est abîmé : on n'écrit pas dessus."""
    try:
        brut = json.loads(FICHIER.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(str(e)) from e
    if not isinstance(brut, dict):
        raise ValueError("pas un objet")
    return {str(k): v for k, v in brut.items() if isinstance(v, dict) and v.get("etat") in ETATS}


def _ecrire(tout: dict[str, dict[str, Any]]) -> None:
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    provisoire = FICHIER.with_suffix(".tmp")
    provisoire.write_text(json.dumps(tout, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(provisoire, FICHIER)


ILLISIBLE = "Refusé : espace/reels.json est illisible, je n'y touche pas. Répare-le ou mets-le de côté."


def _nombre(v: Any) -> int | None:
    return v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 10**10 else None


def noter(reel: str, etat: str = "", vues: Any = None, commentaires: Any = None, lot: str = "") -> str:
    """Change l'état d'un reel ou note ses chiffres. Des vues sans état : il est forcément posté."""
    chiffres = {"vues": vues, "commentaires": commentaires}
    if any(v is not None and _nombre(v) is None for v in chiffres.values()):
        return "Refusé : les vues et les commentaires sont des nombres entiers (12000)."
    chiffres = {k: v for k, v in chiffres.items() if v is not None}
    etat = str(etat or "").strip().casefold() or ("posté" if chiffres else "")
    etat = next((e for e in ETATS if _cle(e) == _cle(etat)), "")
    if not etat:
        return f"Refusé : l'état est {', '.join(ETATS[:-1])} ou {ETATS[-1]}."
    if chiffres and etat != "posté":
        return "Refusé : un reel qui n'est pas posté n'a pas encore de vues."
    if isinstance(p := trouver(reel, lot), str):
        return p
    try:
        tout = suivi()
    except ValueError:
        return ILLISIBLE
    jour, avant = f"{datetime.now():%Y-%m-%d}", tout.get(p.id, {})
    fiche = {"etat": etat, "date": jour}
    if etat == "posté":   # noter ses vues trois jours après ne change pas le jour où il est sorti
        garde = {k: avant[k] for k in ("poste_le", "vues", "commentaires") if k in avant}
        fiche |= {"poste_le": jour, **garde, **chiffres}
    _ecrire({**tout, p.id: fiche})
    return f"Noté : {p.id}, {etat}" + "".join(f", {v} {k}" for k, v in chiffres.items()) + "."


def _milliers(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def bilan(lot: str = "", etat: str = "") -> str:
    """Un lot (le dernier par défaut) : combien prêts, montés, postés, le prochain à sortir, les mieux vus."""
    tous = packs()
    choisis, nom = du_lot(tous, lot)
    if not choisis:
        return "Refusé : je ne trouve pas ce lot." if tous else "Aucun pack de reel dans espace/."
    try:
        tout = suivi()
    except ValueError:
        return ILLISIBLE
    voulu = next((e for e in ETATS if _cle(e) == _cle(str(etat or ""))), "")
    if etat and not voulu:
        return f"Refusé : l'état est {', '.join(ETATS[:-1])} ou {ETATS[-1]}."
    de = {p.id: tout.get(p.id, {}).get("etat", "prêt") for p in choisis}
    lignes = [f"{nom} : {len(choisis)} reel(s), " + ", ".join(
        f"{sum(e == x for e in de.values())} {x}(s)" for x in ETATS) + "."]
    semaine = f"{datetime.now() - timedelta(days=6):%Y-%m-%d}"
    if n := sum(str(f.get("poste_le", "")) >= semaine for f in tout.values()):
        lignes.append(f"Postés ces 7 derniers jours, tous lots : {n}.")
    # Un reel déjà monté sort avant un reel à monter ; ensuite, l'ordre du lot.
    reste = sorted((p for p in choisis if de[p.id] != "posté"), key=lambda p: (de[p.id] != "monté", p.id))
    if reste:
        p = reste[0]
        lignes.append(f"Le prochain à {'poster' if de[p.id] == 'monté' else 'monter'} : {p.id}, « {p.titre} » "
                      f"({p.mot_cle or 'sans mot-clé'}).")
    vus = sorted(((f["vues"], i) for i, f in tout.items() if _nombre(f.get("vues"))), reverse=True)[:3]
    if vus:
        titres = {p.id: p.titre for p in tous}
        lignes.append("Les mieux vus, tous lots : " + " ; ".join(
            f"« {titres.get(i, i)} » {_milliers(v)} vues" for v, i in vus) + ".")
    montres = [p for p in choisis if not voulu or de[p.id] == voulu]
    lignes += [f"- {p.id} [{de[p.id]}] {p.titre} ({p.mot_cle or 'sans mot-clé'})" for p in montres[:LISTE_MAX]]
    if len(montres) > LISTE_MAX:
        lignes.append(f"- … et {len(montres) - LISTE_MAX} autres")
    return "\n".join(lignes)


# --- Copier ------------------------------------------------------------------------------------------------------
QUOI = {"caption": "caption", "dm": "dm", "mot-clé": "mot_cle", "page": "page"}


def copier(reel: str, quoi: str = "caption", lot: str = "") -> str:
    """Met la caption (ou le DM, le mot-clé, la page) d'un reel dans le presse-papiers. Dit ses défauts en passant."""
    nom = next((n for n in QUOI if _cle(n) == _cle(str(quoi or "caption"))), "")
    if not nom:
        return f"Refusé : `quoi` est {', '.join(QUOI)}."
    if isinstance(p := trouver(reel, lot), str):
        return p
    texte = getattr(p, QUOI[nom])
    if not texte:
        return f"Refusé : {p.id} n'a pas de {nom}."
    if not eveil.vers_presse_papiers(texte):
        return "Refusé : le presse-papiers n'a pas voulu du texte."
    d = defauts(p)
    return (f"Copié : {nom} de {p.id} ({len(texte)} caractères)."
            + (f" Attention, ce pack a {len(d)} défaut(s) : verifier_reels pour les voir." if d else ""))


# --- Ses outils --------------------------------------------------------------------------------------------------
def _rendre(resultat: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": resultat}], **({"is_error": True} if resultat.startswith("Refusé") else {})}


_REEL = {"type": "string", "description": "« 7 », le mot-clé (MOTION), des mots du titre, ou « lot21/reel07 »"}
_LOT = {"type": "string", "description": "« lot21 » ; vide = le dernier lot"}


@tool("verifier_reels", "Relit ses packs de reels par du code, sans rien dépenser : mot-clé (le même partout, sans "
      "guillemets dans la caption, dès la première ligne), nombre de hashtags, lien du DM, et surtout un mot-clé qui "
      "mène à deux pages. À faire avant de publier et quand un lot de packs est écrit. `reel` pour un seul, sinon "
      "tout le lot. Corrige ensuite les packs fautifs ; s'il faut changer un mot-clé, demande-lui.",
      {"type": "object", "properties": {"reel": _REEL, "lot": _LOT}})
async def verifier_reels(args: dict[str, Any]) -> dict[str, Any]:
    return _rendre(verifier(args.get("reel", ""), args.get("lot", "")))


@tool("mes_reels", "Où en sont ses reels : combien sont prêts, montés, postés, le prochain à sortir, les mieux vus. "
      "« Il m'en reste combien ? », « je poste quoi aujourd'hui ? ». À voix haute : le nombre et le prochain, jamais "
      "toute la liste.",
      {"type": "object", "properties": {"lot": _LOT, "etat": {"type": "string", "enum": list(ETATS)}}})
async def mes_reels(args: dict[str, Any]) -> dict[str, Any]:
    return _rendre(bilan(args.get("lot", ""), args.get("etat", "")))


@tool("noter_reel", "Note où en est un reel (« le 7 est posté ») : `etat` = prêt, monté (le montage est fini, vérifié) "
      "ou posté (seulement s'il te le dit, ou si tu l'as vu en ligne). `vues` et `commentaires` : ses chiffres, quand "
      "il te les donne (« 12 000 vues » → 12000). Ne poste rien.",
      {"type": "object",
       "properties": {"reel": _REEL, "etat": {"type": "string", "enum": list(ETATS)}, "vues": {"type": "integer"},
                      "commentaires": {"type": "integer"}, "lot": _LOT},
       "required": ["reel"]})
async def noter_reel(args: dict[str, Any]) -> dict[str, Any]:
    return _rendre(noter(args.get("reel", ""), args.get("etat", ""), args.get("vues"), args.get("commentaires"),
                         args.get("lot", "")))


@tool("copier_reel", "Met la caption d'un reel dans son presse-papiers, mot pour mot (« copie la caption du 7 ») : il "
      "n'a plus qu'à coller, aussi sur son iPhone (presse-papiers universel d'Apple). `quoi` = caption, dm, mot-clé "
      "ou page. Ne la lui lis pas.",
      {"type": "object",
       "properties": {"reel": _REEL, "quoi": {"type": "string", "enum": list(QUOI)}, "lot": _LOT},
       "required": ["reel"]})
async def copier_reel(args: dict[str, Any]) -> dict[str, Any]:
    return _rendre(copier(args.get("reel", ""), args.get("quoi", "") or "caption", args.get("lot", "")))


OUTILS_REELS = [verifier_reels, mes_reels, noter_reel, copier_reel]
