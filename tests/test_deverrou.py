"""Déverrouiller le Mac depuis ton téléphone, et les réglages du micro et du Mac dans la page Réglages.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_deverrou.py

Rien ne se tape pour de vrai : le clavier (CGEvent), l'autorisation Accessibilité, ioreg et caffeinate sont
remplacés par des faux, et l'attente ne dort pas. Le mot de passe d'essai ne doit jamais apparaître dans ce que
Steve écrit (jervis.log).
"""

import asyncio
import contextlib
import io
import json
import os
import plistlib
import re
import threading
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import attente, config, deverrou, reglages  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


# --- Le faux Mac -------------------------------------------------------------------------------------------
mac = {"verrouille": True, "bon": "bon-mot-de-passe", "ouvre_apres": 0}
lances: list[tuple] = []
tapes: list[str] = []
attentes: list[float] = []


async def faux_lancer(*cmd, delai=5):
    lances.append(cmd)
    if cmd[:3] == ("/usr/sbin/ioreg", "-n", "Root"):
        if mac["ouvre_apres"] and len([c for c in lances if c[0] == "/usr/sbin/ioreg"]) > mac["ouvre_apres"]:
            mac["verrouille"] = False
        return 0, plistlib.dumps({"IOConsoleUsers": [{"kCGSSessionOnConsoleKey": True,
                                                      "CGSSessionScreenIsLocked": mac["verrouille"]}]})
    return 0, b""


def faux_taper(texte: str) -> bool:
    tapes.append(texte)
    if texte == mac["bon"]:
        mac["verrouille"] = False
    return True


async def fausse_attente(s):
    attentes.append(s)


attente.LANCER = faux_lancer
deverrou.TAPER = faux_taper
deverrou.PEUT_TAPER = lambda: True
deverrou.ATTENDRE = fausse_attente
config.DEVERROUILLER, config.DEVERROUILLER_ESSAIS = True, 3


def essai(mot_de_passe, appareil="iPhone"):
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        r = asyncio.run(deverrou.deverrouiller(mot_de_passe, appareil))
    return r, sortie.getvalue()


def remettre(verrouille=True):
    mac["verrouille"], mac["ouvre_apres"] = verrouille, 0
    lances.clear(); tapes.clear(); attentes.clear()
    deverrou._ESSAIS.clear()


# --- 1. Les gardes, avant de taper quoi que ce soit ------------------------------------------------------
remettre()
config.DEVERROUILLER = False
r, _ = essai(mac["bon"])
verifier("coupé (Réglages) : rien n'est tapé", (r["ok"], "coupé" in r["message"], tapes, lances), (False, True, [], []))
config.DEVERROUILLER = True

for nom, valeur in (("vide", ""), ("pas un texte", 1234), ("None", None), ("deux lignes", "a\nb"), ("trop long", "x" * 300)):
    r, _ = essai(valeur)
    verifier(f"mot de passe {nom} : refusé, rien n'est tapé", (r["ok"], tapes), (False, []))

remettre(verrouille=False)
r, _ = essai(mac["bon"])
verifier("Mac déjà déverrouillé : ton mot de passe n'est tapé nulle part (jamais dans une autre app)",
         (r["ok"], "déjà déverrouillé" in r["message"], tapes, deverrou._ESSAIS), (True, True, [], []))

remettre()
deverrou.PEUT_TAPER = lambda: False
r, _ = essai(mac["bon"])
verifier("pas d'autorisation Accessibilité : il le dit, rien n'est tapé, l'essai n'est pas compté",
         (r["ok"], "Accessibilité" in r["message"], tapes, deverrou._ESSAIS), (False, True, [], []))
deverrou.PEUT_TAPER = lambda: True

# Déverrouillé entre le réveil de l'écran et la frappe (tu es arrivé devant) : on ne tape pas.
remettre()
mac["ouvre_apres"] = 1
r, _ = essai(mac["bon"])
verifier("déverrouillé juste avant de taper : il ne tape pas", (r["ok"], tapes), (True, []))

# --- 2. Le bon mot de passe ----------------------------------------------------------------------------------
remettre()
r, journal = essai(mac["bon"])
verifier("le bon mot de passe : tapé une fois, le Mac s'ouvre", (r["ok"], "déverrouillé ✓" in r["message"], tapes),
         (True, True, [mac["bon"]]))
verifier("… l'écran est réveillé d'abord (caffeinate -u), sans rien d'autre",
         [c for c in lances if c[0] != "/usr/sbin/ioreg"], [("/usr/bin/caffeinate", "-u", "-t", "3")])
verifier("… le journal note d'où, jamais le mot de passe", ("iPhone" in journal, mac["bon"] in journal), (True, False))
verifier("… et il rappelle de reverrouiller", "reverrouiller" in r["message"], True)

# --- 3. Le mauvais, et la limite des essais ------------------------------------------------------------------
remettre()
r, journal = essai("mauvais-mot-de-passe")
verifier("un mauvais mot de passe : toujours verrouillé, il le dit", (r["ok"], "Toujours verrouillé" in r["message"]),
         (False, True))
verifier("… il a regardé un moment, sans dormir pour de vrai", (len(attentes) >= 10, sum(attentes) <= 12), (True, True))
verifier("… rien de ce que tu as tapé dans le journal ni dans la réponse",
         ("mauvais-mot-de-passe" in journal, "mauvais-mot-de-passe" in json.dumps(r, ensure_ascii=False)), (False, False))
essai("mauvais-2"); essai("mauvais-3")
tapes.clear()
r, _ = essai(mac["bon"])
verifier(f"{config.DEVERROUILLER_ESSAIS} essais par quart d'heure, pas un de plus", (r["ok"], "Trop d'essais" in r["message"],
                                                                                   tapes), (False, True, []))
verifier("… il dit dans combien de minutes", bool(re.search(r"dans \d+ min", r["message"])), True)
deverrou._ESSAIS[:] = [t - deverrou._FENETRE_S - 1 for t in deverrou._ESSAIS]
r, _ = essai(mac["bon"])
verifier("… un quart d'heure plus tard, ça repart", (r["ok"], tapes), (True, [mac["bon"]]))

remettre()
deverrou.TAPER = lambda texte: False
r, _ = essai(mac["bon"])
verifier("le clavier refuse : il le dit", (r["ok"], "pas pu taper" in r["message"]), (False, True))
deverrou.TAPER = faux_taper

# --- 4. Le vrai clavier : en mémoire seulement ---------------------------------------------------------------
source = __import__("inspect").getsource(deverrou)
verifier("le vrai clavier : CGEvent dans le processus, ni commande, ni fichier, ni presse-papiers",
         ("CGEventKeyboardSetUnicodeString" in source, "subprocess" in source, "pbcopy" in source, "open(" in source,
          "osascript" in source), (True, False, False, False, False))
verifier("… Steve (le modèle) n'a aucun outil pour déverrouiller",
         [f for f in ("outils.py", "brain.py", "fond.py", "permissions.py")
          if re.search(r"\bdeverrou\b", Path("jervis", f).read_text(encoding="utf-8"))], [])

# --- 5. Quand il te demande de déverrouiller, il dit la voie du téléphone -------------------------------------
prevenus: list[str] = []


async def faux_prevenir(phrase, geste):
    prevenus.append(phrase)
    return "notification"
vrai_prevenir, attente.prevenir = attente.prevenir, faux_prevenir
vrai_jusqu_a, attente._jusqu_a = attente._jusqu_a, (lambda *a, **k: asyncio.sleep(0, True))
remettre()
asyncio.run(attente._deverrouiller())
verifier("« déverrouille » : il dit aussi ta page sur le téléphone", "Déverrouiller" in prevenus[-1], True)
config.DEVERROUILLER = False
asyncio.run(attente._deverrouiller())
verifier("… pas quand c'est coupé", "téléphone" in prevenus[-1], False)
config.DEVERROUILLER = True
attente.prevenir, attente._jusqu_a = vrai_prevenir, vrai_jusqu_a

# --- 6. La page Réglages : le micro et ton Mac ---------------------------------------------------------------
propres, erreurs = reglages.valider({"MICRO": "Écouteurs", "DEVERROUILLER": "non", "VERROU": "oui",
                                     "RESTER_EVEILLE": "on", "REVERROUILLER": "0"})
verifier("Réglages : les choix sont rangés propres",
         (propres, erreurs), ({"MICRO": "ecouteurs", "DEVERROUILLER": "non", "VERROU": "oui", "RESTER_EVEILLE": "oui",
                               "REVERROUILLER": "non"}, []))
verifier("… « système », « auto », un bout de nom de micro, ou vide (le défaut)",
         [reglages.valider({"MICRO": m})[0].get("MICRO") for m in ("Système", "auto", "Yeti", "")],
         ["systeme", "auto", "Yeti", ""])
verifier("… un micro au nom bizarre, ou un oui/non illisible : refusés",
         [bool(reglages.valider(d)[1]) for d in ({"MICRO": "<script>"}, {"VERROU": "peut-être"},
                                                 {"RESTER_EVEILLE": ["oui", "non"]})], [True, True, True])
e = reglages.etat()
verifier("… la page voit ce qui tourne et les choix proposés",
         ({n: e["en_service"][n] for n in ("MICRO", "DEVERROUILLER")}, e["choix"]["MICRO"], e["choix"]["VERROU"]),
         ({"MICRO": config.MICRO, "DEVERROUILLER": "oui"}, ["ecouteurs", "auto", "systeme"], ["oui", "non"]))
page = Path("jervis/reglages.html").read_text(encoding="utf-8")
verifier("… chaque réglage a sa place dans la page (sinon elle casse)",
         [n for n in reglages.NOMS if f'data-t="{n}"' not in page or f'data-a="{n}"' not in page
          or f'id="{n}"' not in page], [])
verifier("… et un réglage choisi sur la page compte au prochain lancement (lu comme une variable)",
         all(f'_env("{n}"' in Path("jervis/config.py").read_text(encoding="utf-8") for n in reglages.CHOIX), True)

# --- 7. Le micro par défaut : tes écouteurs ------------------------------------------------------------------
verifier("le micro par défaut : celui de tes écouteurs", "ecouteurs" in Path("jervis/config.py").read_text(
    encoding="utf-8").split('MICRO = _env("MICRO", ')[1][:12], True)

print(f"\n{'✅' if not echecs else '❌'} deverrou : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
