"""Les noms qu'il entend de travers : « Méry » pour Marie, « Jean-Luc Godart » pour Godard.

La transcription (Parakeet ou Whisper, sur le Mac) écrit ce qu'elle entend, et un nom propre qu'elle ne connaît pas
sort souvent écorché. Ici, sur le Mac, chaque nom propre de ta phrase est comparé, à l'oreille (une clé phonétique
du français), aux noms de tes contacts et aux mots de ton lexique : s'il ressemble à l'un d'eux sans être écrit
pareil, une courte note est glissée à la fin de ta phrase pour Claude (« "Méry" ressemble à Marie Dupont, dans tes
contacts »). Il s'en sert si ça colle à ta demande et te demande en cas de doute, au lieu d'écrire à la mauvaise
personne. Rien ne part ailleurs que dans ta demande ; le son, lui, ne quitte jamais le Mac.

Réglages : JERVIS_NOMS=non pour couper, JERVIS_NOMS_RESSEMBLANCE (0,75 par défaut ; plus haut = moins de notes).
"""

from __future__ import annotations

import difflib
import re
import unicodedata

from . import config

# Du plus long au plus court : chaque son du français vers une lettre (A = an/en, I = in/un, O = on, S = ch).
_SONS = [("eaux", "o"), ("eau", "o"), ("aux", "o"), ("ain", "I"), ("ein", "I"), ("aim", "I"), ("oin", "wI"),
         ("ph", "f"), ("ch", "S"), ("sch", "S"), ("sh", "S"), ("qu", "k"), ("gu", "g"), ("ck", "k"), ("cc", "k"),
         ("ou", "u"), ("oi", "wa"), ("oy", "wa"), ("au", "o"), ("ai", "e"), ("ei", "e"), ("ay", "e"), ("ey", "e"),
         ("an", "A"), ("am", "A"), ("en", "A"), ("em", "A"), ("in", "I"), ("im", "I"), ("un", "I"), ("ym", "I"),
         ("yn", "I"), ("on", "O"), ("om", "O"), ("th", "t"), ("gn", "n"), ("ll", "l")]
_LETTRES = str.maketrans({"c": "k", "q": "k", "x": "s", "z": "s", "w": "v", "y": "i", "h": ""})
_MOT = re.compile(r"[^\W\d_][\w'’-]{2,}")


def _sans_accents(mot: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", mot) if unicodedata.category(c) != "Mn")


def cle(mot: str) -> str:
    """La clé phonétique d'un mot : deux mots qui se prononcent pareil en français ont (presque) la même."""
    m = re.sub(r"[^a-z]", "", _sans_accents(mot.casefold()))
    if not m:
        return ""
    m = re.sub(r"(?:es|e|s|t|d|x|z)$", "", m) or m[:1]   # les lettres finales muettes
    m = re.sub(r"ch(?=[lr])", "k", m)   # « Chloé », « Christophe »
    m = re.sub(r"c(?=[eiy])", "s", m)
    m = re.sub(r"g(?=[eiy])", "j", m)
    m = re.sub(r"(?<=[aeiouy])s(?=[aeiouy])", "z", m)
    i, sortie = 0, []
    while i < len(m):
        for son, lettre in _SONS:
            # « an », « on »… ne sont des voyelles nasales que devant une consonne ou à la fin (pas « Anne »)
            if m.startswith(son, i) and not (son[-1] in "mn" and len(son) == 2 and i + 2 < len(m) and m[i + 2] in "aeiouyhmn"):
                sortie.append(lettre)
                i += len(son)
                break
        else:
            sortie.append(m[i])
            i += 1
    m = "".join(sortie).translate(_LETTRES)
    m = re.sub(r"[éèêë]", "e", m)
    return re.sub(r"(.)\1+", r"\1", m)   # les lettres doublées : une seule


def noms_connus() -> dict[str, str]:
    """Chaque mot d'un nom connu (minuscules) → le nom entier : tes contacts, et ce que ton lexique corrige."""
    connus: dict[str, str] = {}
    try:
        from . import reponses
        noms = set(reponses.carnet().values())
    except Exception:
        noms = set()
    try:
        from . import lexique
        noms |= {voulu for _entendu, voulu in lexique.paires()}
    except Exception:
        pass
    for nom in noms:
        for mot in _MOT.findall(str(nom)):
            if mot[:1].isupper() and len(mot) >= 3:
                connus.setdefault(mot.casefold(), str(nom).strip())
    return connus


def _a_moi(mot: str) -> bool:
    """Son nom à lui (Steve, et ce que la transcription en fait : config.NOM) : jamais « corrigé »."""
    if mot.casefold() == config.PRENOM.casefold():
        return True
    try:
        return re.search(config.NOM, mot, re.IGNORECASE) is not None
    except re.error:
        return False


def noms_proches(texte: str, connus: dict[str, str] | None = None) -> list[tuple[str, list[str]]]:
    """Les noms propres de la phrase qui ressemblent à l'oreille à un nom connu sans être écrits pareil :
    [(mot entendu, [noms connus, 2 au plus])], 3 mots au plus."""
    connus = noms_connus() if connus is None else connus
    if not connus:
        return []
    cles = {}
    for mot, nom in connus.items():
        cles.setdefault(cle(mot), set()).add(nom)
    seuil = config.NOMS_RESSEMBLANCE
    trouves: list[tuple[str, list[str]]] = []
    for m in _MOT.finditer(texte):
        mot = m.group().strip("'’-")
        avant = texte[:m.start()].rstrip()
        if not mot[:1].isupper() or not avant or avant[-1] in ".!?…:«\"" or mot.casefold() in connus or _a_moi(mot):
            continue   # pas un nom propre (début de phrase), ou déjà un nom connu, ou le tien
        k = cle(mot)
        if len(k) < 3:
            continue
        notes = []
        for kc, noms in cles.items():
            r = 1.0 if kc == k else difflib.SequenceMatcher(None, k, kc).ratio()
            if r >= seuil and abs(len(kc) - len(k)) <= 2:
                notes += [(r, n) for n in noms]
        if notes:
            meilleurs = [n for _r, n in sorted(notes, key=lambda x: (-x[0], x[1]))]
            trouves.append((mot, list(dict.fromkeys(meilleurs))[:2]))
        if len(trouves) >= 3:
            break
    return trouves


def note(texte: str) -> str:
    """La note glissée après ta phrase dite à voix haute ("" s'il n'y a rien à signaler, ou en cas de pépin)."""
    try:
        proches = noms_proches(texte)
    except Exception:
        return ""
    if not proches:
        return ""
    morceaux = "; ".join(f"« {mot} » ressemble à {' ou '.join(noms)}" for mot, noms in proches)
    return (f"\n(À l'oreille, la transcription écorche parfois les noms : {morceaux}, dans ses contacts ou son "
            "lexique. Si c'est de cette personne qu'il parle, prends ce nom ; dans le doute avant d'écrire, "
            "d'appeler ou d'envoyer, demande-lui. Sinon ignore cette note.)")


def proches_du_carnet(nom: str) -> list[str]:
    """Pour chercher_contact sans résultat : les noms de tes contacts qui sonnent comme celui cherché."""
    try:
        connus = noms_connus()
        cles = [k for k in map(cle, _MOT.findall(str(nom))) if len(k) >= 3]
        notes = sorted(((max(difflib.SequenceMatcher(None, k, cle(mot)).ratio() for k in cles), n)
                        for mot, n in connus.items()), key=lambda x: (-x[0], x[1])) if cles else []
        return list(dict.fromkeys(n for r, n in notes if r >= config.NOMS_RESSEMBLANCE))[:3]
    except Exception:
        return []
