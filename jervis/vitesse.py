"""La vitesse de sa voix : « parle plus vite », « ralentis », « parle normalement », ou la page Réglages.

Un seul réglage, VITESSE, en pour cent (« +8% », le défaut : sa vitesse normale), pour toutes ses voix :
- la voix Microsoft le prend tel quel (son `rate`) ;
- la voix du Mac (Pocket TTS, voix_locale.py) n'a pas de bouton de vitesse : chaque phrase est resserrée ou
  étirée ici, sur le Mac, sans changer la hauteur de la voix (WSOLA : des tranches de 30 ms recollées là où elles
  se ressemblent le plus, ce qui garde une voix nette, sans l'écho d'un vocodeur) ;
- la voix macOS de secours (say) a son débit en mots par minute, mis à l'échelle (DEBIT).

Dit à voix haute, le changement compte tout de suite et reste pour les prochains lancements (reglages.json).
Une variable JERVIS_VITESSE l'emporte toujours au démarrage.
"""

from __future__ import annotations

import os
import re

import numpy as np

from . import config

DEFAUT = 8          # « +8% » : sa vitesse normale (celle de toujours)
PAS = 12            # « plus vite » : +12 points
PLUS_LENT, PLUS_VITE = -30, 60
# Les crans de la page Réglages (elle accepte aussi n'importe quel « +15% » entre les deux bornes).
NIVEAUX = {"lente": -10, "normale": DEFAUT, "rapide": 25, "tres_rapide": 40}
_NOMS = {"lente": "lente", "lent": "lente", "normale": "normale", "normal": "normale", "rapide": "rapide",
         "vite": "rapide", "tres_rapide": "tres_rapide", "très rapide": "tres_rapide", "tres rapide": "tres_rapide"}


def texte(pourcent: int) -> str:
    """15 → « +15% » ; -10 → « -10% » (le format que la voix Microsoft attend)."""
    return f"{pourcent:+d}%"


def lire(valeur: object) -> int | None:
    """« +15% », « -10 », « rapide », « très rapide » → le pourcentage ; None si illisible ou hors bornes."""
    if not isinstance(valeur, str):
        return None
    v = valeur.strip().casefold()
    if v in _NOMS:
        return NIVEAUX[_NOMS[v]]
    if not (m := re.fullmatch(r"([+-]?)\s*(\d{1,3})\s*%?", v)):
        return None
    p = int(m.group(2)) * (-1 if m.group(1) == "-" else 1)
    return p if PLUS_LENT <= p <= PLUS_VITE else None


def pourcent() -> int:
    """La vitesse en service (config.VITESSE), le défaut si elle est illisible."""
    p = lire(config.VITESSE)
    return DEFAUT if p is None else p


def facteur() -> float:
    """De combien la voix du Mac va plus vite que d'habitude (1.0 à la vitesse normale)."""
    return (1 + pourcent() / 100) / (1 + DEFAUT / 100)


def debit() -> str:
    """Le débit de la voix macOS de secours (say -r), à la même échelle."""
    try:
        return str(max(90, min(400, round(int(config.DEBIT) * facteur()))))
    except ValueError:
        return config.DEBIT


# --- Resserrer une phrase sans changer la hauteur de la voix (WSOLA) ----------------------------------------
_TRANCHE_S = 0.03     # 30 ms : une période de voix ou plus, même grave
_JEU_S = 0.008        # on cherche à ±8 ms où recoller
_PAS_RECHERCHE = 4    # la ressemblance se compare un échantillon sur quatre (assez fin pour la voix, 16× moins cher)


def etirer(son: np.ndarray, f: float | None = None, taux: int = 48000) -> np.ndarray:
    """La phrase `f` fois plus vite (f > 1) ou plus lentement (f < 1), à la même hauteur. Mono float32."""
    f = facteur() if f is None else f
    if abs(f - 1) < 0.02 or len(son) < taux * _TRANCHE_S * 4:
        return son
    x = np.asarray(son, dtype=np.float32)
    n = int(taux * _TRANCHE_S)
    h = n // 2                                   # pas de synthèse : les tranches se recouvrent de moitié
    ha = max(1, int(round(h * f)))               # pas d'analyse : plus grand → plus vite
    jeu = int(taux * _JEU_S)
    fenetre = np.hanning(n).astype(np.float32)
    marge = np.zeros(jeu + n + ha, dtype=np.float32)
    x_pad = np.concatenate([np.zeros(jeu, dtype=np.float32), x, marge])
    tranches = max(1, (len(x) - n) // ha + 1)
    y = np.zeros(tranches * h + n, dtype=np.float32)
    poids = np.zeros_like(y)
    precedent = jeu
    for k in range(tranches):
        nominal = k * ha + jeu
        if k:
            suite = x_pad[precedent + h: precedent + h + n: _PAS_RECHERCHE]   # ce qui suivrait naturellement
            zone = x_pad[nominal - jeu: nominal + jeu + n: _PAS_RECHERCHE]
            if len(zone) >= len(suite) and suite.any():
                ressemblance = np.correlate(zone, suite, mode="valid")
                position = nominal - jeu + int(np.argmax(ressemblance)) * _PAS_RECHERCHE
            else:
                position = nominal
        else:
            position = nominal
        y[k * h: k * h + n] += x_pad[position: position + n] * fenetre
        poids[k * h: k * h + n] += fenetre
        precedent = position
    y /= np.maximum(poids, 1e-3)
    return y[: int(len(x) / f)].astype(np.float32)


# --- « Parle plus vite » ------------------------------------------------------------------------------------
_POLI = r"(?:(?:bon|ok|okay|allez|et|alors|est-ce que|tu peux|peux-tu|tu pourrais|essaie de|essaye de)\s+)*"
_VERBE = r"(?:parler|parles?|parlez|causer?|lire|lis|répondre|réponds|aller|va|vas)"
_DOSE = r"(?:un (?:petit )?peu\s+|encore\s+|beaucoup\s+|bien\s+)?"
_PLUS = rf"{_VERBE}\s+{_DOSE}(?:plus vite|plus rapidement|moins lentement)|acc[ée]l[èée]re[sz]?|{_DOSE}plus vite"
_MOINS = (rf"{_VERBE}\s+{_DOSE}(?:moins vite|plus lentement|moins rapidement)|ralenti[sz]?|{_DOSE}moins vite"
          rf"|{_DOSE}plus lentement")
_NORMAL = (rf"(?:{_VERBE}|reviens|remets(?:-toi)?|reprends)\s+(?:à\s+)?(?:une\s+|la\s+|ta\s+)?(?:vitesse\s+)?"
           r"normale(?:ment)?|vitesse normale")
_FIN = r"(?:\s+(?:un peu|un petit peu|encore|s'il te pla[iî]t|stp|maintenant|merci|steuplé|stp))*"
DEMANDE = re.compile(rf"{_POLI}(?:(?P<plus>{_PLUS})|(?P<moins>{_MOINS})|(?P<normal>{_NORMAL})){_FIN}", re.IGNORECASE)


def demande(phrase: str | None) -> str | None:
    """« Parle un peu plus vite s'il te plaît » → « plus » ; « ralentis » → « moins » ; « parle normalement »
    → « normal ». Seulement si toute la phrase ne parle que de ça (sinon c'est pour Claude)."""
    if not phrase:
        return None
    propre = re.sub(r"\s+", " ", re.sub(r"[,.!?;:…]+", " ", phrase.replace("’", "'"))).strip()
    if not (m := DEMANDE.fullmatch(propre)):
        return None
    return next(sens for sens in ("plus", "moins", "normal") if m.group(sens))


def regler(p: int) -> str | None:
    """Met la vitesse à `p` % tout de suite, et la garde pour les prochains lancements. Rend un mot sur ce qui
    ne durera pas (une variable JERVIS_VITESSE la remettra au démarrage), ou None."""
    from . import reglages   # (tard : reglages importe ce module)
    config.VITESSE = texte(p)
    if reglages.fichier() is not None:
        try:
            reglages.ecrire({"VITESSE": "" if p == DEFAUT else texte(p)})
        except OSError:
            return "je n'ai pas pu la garder pour la prochaine fois"
    if os.environ.get("JERVIS_VITESSE") is not None:
        return "ta variable JERVIS_VITESSE la remettra au prochain lancement"
    return None


def changer(sens: str) -> str:
    """« plus », « moins » ou « normal » : change la vitesse et rend la phrase qu'il dit (à la nouvelle vitesse)."""
    avant = pourcent()
    apres = DEFAUT if sens == "normal" else max(PLUS_LENT, min(PLUS_VITE, avant + (PAS if sens == "plus" else -PAS)))
    if apres == avant:
        return {"plus": "Je suis déjà au plus vite.", "moins": "Je suis déjà au plus lent.",
                "normal": "Je parle déjà à ma vitesse normale."}[sens]
    mot = regler(apres)
    phrase = {"plus": "D'accord, je parle plus vite.", "moins": "D'accord, je ralentis.",
              "normal": "Je reprends ma vitesse normale."}[sens]
    return f"{phrase[:-1]}, mais {mot}." if mot else phrase
