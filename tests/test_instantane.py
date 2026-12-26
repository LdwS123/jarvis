"""Les ordres simples sans Claude : ce qu'il reconnaît (et surtout ce qu'il laisse à Claude), et que le geste
raté lui rend la main.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_instantane.py

Rien n'est joué pour de vrai : les gestes (molette, clavier, open, osascript) sont remplacés par des faux.
"""

import os
import threading
from datetime import datetime

threading.Timer(60, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import config, instantane  # noqa: E402

config.CHROME_APP = "Google Chrome"   # le même résultat, que Chrome soit installé ici ou non
from jervis.instantane import Action, CMD, CTRL, MAJ, TOUCHES, reconnaitre  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


def genre(texte: str):
    a = reconnaitre(texte)
    return a.genre if a else None


# ── défilement ──
verifier("descends", reconnaitre("Descends."), Action("defiler", -500, "", True))
verifier("monte", reconnaitre("remonte"), Action("defiler", 500, "", True))
verifier("un peu plus bas", reconnaitre("descends un peu").valeur, -150)
verifier("beaucoup", reconnaitre("descends beaucoup").valeur, -1500)
verifier("une page", reconnaitre("remonte d'une page").valeur, 900)
verifier("poli, avec le nom", reconnaitre("Peux-tu descendre, s'il te plaît ?").valeur, -500)
verifier("tout en bas", reconnaitre("va tout en bas").valeur, (TOUCHES["fin"], 0))
verifier("tout en haut", reconnaitre("remonte tout en haut").valeur, (TOUCHES["debut"], 0))
verifier("contradictoire : Claude", reconnaitre("monte tout en bas"), None)

# ── raccourcis ──
verifier("copie", reconnaitre("Copie").valeur, (TOUCHES["c"], CMD))
verifier("annule la dernière action", reconnaitre("annule la dernière action").valeur, (TOUCHES["z"], CMD))
verifier("refais", reconnaitre("refais").valeur, (TOUCHES["z"], CMD | MAJ))
verifier("nouvel onglet", reconnaitre("nouvel onglet").valeur, (TOUCHES["t"], CMD))
verifier("onglet précédent", reconnaitre("onglet précédent").valeur, (TOUCHES["tab"], CTRL | MAJ))
verifier("recharge la page", reconnaitre("recharge la page").valeur, (TOUCHES["r"], CMD))

# ── ouvrir une app ──
verifier("ouvre Safari", reconnaitre("Ouvre Safari.").valeur, "Safari")
verifier("alias chrome", reconnaitre("ouvre chrome").valeur, "Google Chrome")
verifier("alias réglages", reconnaitre("lance les réglages"), None)  # « les » : pas une app nommée, Claude
verifier("alias réglages 2", reconnaitre("ouvre réglages").valeur, "System Settings")
verifier("app inconnue : on essaie", reconnaitre("ouvre Blender").valeur, "Blender")
verifier("mon mail : Claude", reconnaitre("ouvre mon mail"), None)
verifier("un fichier : Claude", reconnaitre("ouvre le fichier des comptes"), None)
verifier("un site inconnu : Claude", reconnaitre("ouvre le site de ma banque"), None)
verifier("onglet : pas une app", genre("ouvre un nouvel onglet"), "raccourci")  # c'est un raccourci, pas « Nouvel Onglet.app »
verifier("trop long : Claude", reconnaitre("ouvre safari et cherche des billets pour Lisbonne"), None)

# ── volume ──
verifier("monte le volume", reconnaitre("monte le volume").valeur, ("pas", 12))
verifier("baisse le son", reconnaitre("baisse le son").valeur, ("pas", -12))
verifier("volume à 40", reconnaitre("mets le volume à 40").valeur, ("niveau", 40))
verifier("volume à 40 %", reconnaitre("volume à 40 %").valeur, ("niveau", 40))
verifier("volume à 140 : Claude", reconnaitre("volume à 140"), None)
verifier("volume max", reconnaitre("mets le volume au maximum").valeur, ("niveau", 100))
verifier("plus fort", reconnaitre("plus fort").valeur, ("pas", 12))

# ── heure et date ──
verifier("l'heure", genre("Quelle heure est-il ?"), "heure")
verifier("la date", genre("on est quel jour"), "date")
verifier("heure ronde", instantane.dire_heure(datetime(2026, 12, 18, 9, 0)), "Il est 9 heures.")
verifier("heure", instantane.dire_heure(datetime(2026, 12, 18, 22, 25)), "Il est 22 heures 25.")
verifier("heure à un chiffre", instantane.dire_heure(datetime(2026, 12, 18, 22, 5)), "Il est 22 heures 5.")
verifier("date", instantane.dire_date(datetime(2026, 12, 18)), "On est vendredi 18 décembre 2026.")
verifier("premier du mois", instantane.dire_date(datetime(2026, 12, 1)), "On est mardi 1er décembre 2026.")

# ── ce qui doit RESTER à Claude ──
for phrase in ["descends dans la cave voir si la chaudière marche", "copie le fichier sur la clé USB",
               "annule", "annule ça", "enregistre", "retour", "continue", "colle ça dans le mail à Paul et envoie-le", "annule mon rendez-vous de demain",
               "ferme tout", "supprime ce dossier", "enregistre mes comptes dans le coffre",
               "monte me voir", "quelle heure est la réunion avec Paul", "le volume du morceau est trop fort",
               "", "   ", "euh", "oui", "pause", "stop", "ouvre", "raconte-moi une blague"]:
    verifier(f"Claude garde : {phrase!r}", reconnaitre(phrase), None)

# ── « encore » ──
instantane._memoire.action, instantane._memoire.quand = None, 0.0
verifier("encore sans rien avant", reconnaitre("encore"), None)
a = reconnaitre("descends")
instantane._memoire.action, instantane._memoire.quand = a, 1000.0
verifier("encore juste après", reconnaitre("encore", maintenant=1010.0), a)
verifier("encore trop tard", reconnaitre("encore", maintenant=1000.0 + instantane.REPETITION_S + 1), None)

# ── corriger un défilement (« trop loin », « encore deux fois ») ──
instantane._memoire.action, instantane._memoire.quand = instantane.Action("defiler", -500, repetable=True), 1000.0
for phrase, pixels in [("trop loin", 250), ("Non, trop bas.", 250), ("C'est trop loin", 250), ("reviens un peu", 250),
                       ("encore deux fois", -1000), ("encore 3 fois", -1500)]:
    corrige = reconnaitre(phrase, maintenant=1005.0)
    verifier(f"corriger : {phrase}", corrige and (corrige.genre, corrige.valeur), ("defiler", pixels))
verifier("corriger : « trop haut » après être descendu : Claude", reconnaitre("trop haut", maintenant=1005.0), None)
verifier("corriger : trop tard", reconnaitre("trop loin", maintenant=1000.0 + instantane.REPETITION_S + 1), None)
instantane._memoire.action = instantane.Action("volume", 10, repetable=True)
verifier("corriger : pas après un autre geste", reconnaitre("trop loin", maintenant=1005.0), None)
instantane._memoire.action = None
instantane._memoire.action = reconnaitre("copie")  # un raccourci ne se répète pas
verifier("copie ne se répète pas", instantane._memoire.action.repetable, False)

# ── préambules de politesse tels qu'ils sont dits (relevés dans le journal) ──
verifier("« est-ce que tu peux m'ouvrir Chrome »", reconnaitre("Est-ce que tu peux m'ouvrir Chrome?").valeur, "Google Chrome")
verifier("« est-ce que tu peux descendre »", reconnaitre("Est-ce que tu peux descendre ?").valeur, -500)
verifier("« alors descends »", reconnaitre("Alors descends").valeur, -500)
verifier("« ok monte un peu »", reconnaitre("ok monte un peu").valeur, 150)
verifier("« peux-tu m'ouvrir Safari puis descendre »", genre("peux-tu m'ouvrir Safari puis descendre"), "suite")

# ── sites connus : ouverts d'un coup, sans modèle ──
verifier("naviguer sur YouTube", reconnaitre("Est-ce que tu peux naviguer sur YouTube ?").valeur, "https://www.youtube.com")
verifier("va sur gmail", reconnaitre("va sur gmail").valeur, "https://mail.google.com")
verifier("ouvre youtube.com", reconnaitre("ouvre youtube.com").valeur, "https://www.youtube.com")
verifier("un site inconnu : Claude", reconnaitre("va sur boursorama"), None)
verifier("le nom seul : rien", reconnaitre("youtube"), None)
verifier("« raconte youtube » : Claude", reconnaitre("raconte youtube"), None)
verifier("une adresse dite : Claude", reconnaitre("va sur evil point com"), None)
verifier("site puis défiler", [e.genre for e in reconnaitre("va sur youtube puis descends").valeur], ["site", "defiler"])

# ── exécution (faux gestes) ──
journal: list[tuple] = []
instantane._defiler = lambda px: journal.append(("defiler", px)) or True
instantane._raccourci = lambda t, m: journal.append(("raccourci", t, m)) or True
instantane._ouvrir_app = lambda nom: journal.append(("ouvrir", nom)) or (nom != "Inconnu")
instantane._ouvrir_site = lambda url: journal.append(("site", url)) or True
instantane._osascript = lambda s: journal.append(("osa", s)) or ("50" if s.startswith("output") else "")

instantane._memoire.action = None
verifier("exécute le défilement", instantane.executer(reconnaitre("descends")), "")
verifier("…avec la molette", journal[-1], ("defiler", -500))
verifier("le défilement est mémorisé", instantane._memoire.action is not None, True)
verifier("exécute un raccourci", instantane.executer(reconnaitre("colle")), "")
verifier("…avec le clavier", journal[-1], ("raccourci", TOUCHES["v"], CMD))
verifier("le raccourci n'est pas mémorisé", instantane._memoire.action, None)
verifier("ouvre l'app", instantane.executer(reconnaitre("ouvre safari")), "Safari.")
verifier("…avec open -a", journal[-1], ("ouvrir", "Safari"))
verifier("ouvre le site", instantane.executer(reconnaitre("va sur youtube")), "")
verifier("…avec open <url>", journal[-1], ("site", "https://www.youtube.com"))
verifier("app introuvable : Claude reprend", instantane.executer(Action("ouvrir", "Inconnu")), None)
verifier("monte le volume (50 → 62)", instantane.executer(reconnaitre("monte le volume")), "")
verifier("…réglé à 62", journal[-1], ("osa", "set volume output volume 62"))
verifier("volume fixé", instantane.executer(reconnaitre("volume à 30")), "Volume à 30.")
verifier("…réglé à 30", journal[-1], ("osa", "set volume output volume 30"))
instantane._osascript = lambda s: None
verifier("macOS muet : Claude reprend", instantane.executer(reconnaitre("baisse le volume")), None)
instantane._defiler = lambda px: False
verifier("molette refusée : Claude reprend", instantane.executer(reconnaitre("descends")), None)


def casse(px):
    raise OSError("pas de CoreGraphics")


instantane._defiler = casse
verifier("une exception ne coupe pas la conversation", instantane.executer(reconnaitre("descends")), None)
verifier("l'heure se dit", instantane.executer(reconnaitre("quelle heure est-il")).startswith("Il est "), True)

# ── enchaînements : « ouvre Safari, puis descends, puis nouvel onglet » ──
instantane.PAUSE_OUVRIR_S = instantane.PAUSE_GESTE_S = 0
from jervis import vision  # noqa: E402
vision.souris = lambda: (100.0, 100.0)  # la souris ne bouge pas pendant les tests (la vraie pourrait)
a = reconnaitre("Ouvre Safari, puis descends, puis nouvel onglet")
verifier("une suite de 3", (a.genre, len(a.valeur)), ("suite", 3))
verifier("…dans l'ordre", [e.genre for e in a.valeur], ["ouvrir", "defiler", "raccourci"])
verifier("« et puis » / « ensuite »", genre("descends et puis copie ensuite colle"), "suite")
verifier("« après ça »", genre("ouvre safari après ça descends"), "suite")
verifier("polie, ordres connus", genre("ouvre safari puis descends s'il te plaît"), "suite")
verifier("un morceau inconnu : tout à Claude", genre("ouvre safari puis écris à Paul"), None)
verifier("« et » seul ne coupe pas", genre("ouvre safari et chrome"), None)
verifier("« encore » dans une suite : Claude", genre("descends puis encore"), None)
verifier("morceau vide : Claude", genre("descends puis"), None)
verifier("6 étapes : Claude", genre("descends puis monte puis copie puis colle puis annule la dernière action puis refais"), None)
verifier("une suite n'est pas imbriquée", genre("descends puis monte puis copie"), "suite")
journal.clear()
instantane._defiler = lambda px: journal.append(("defiler", px)) or True
instantane._osascript = lambda s: journal.append(("osa", s)) or ("50" if s.startswith("output") else "")
dit = instantane.executer(reconnaitre("ouvre safari puis descends puis colle puis quelle heure est-il"))
verifier("la suite se joue dans l'ordre", journal[-3:], [("ouvrir", "Safari"), ("defiler", -500), ("raccourci", TOUCHES["v"], CMD)])
verifier("…et dit ce qu'il y a à dire", dit.startswith("Safari. Il est "), True)
verifier("« encore » après une suite : rien", instantane._memoire.action, None)
journal.clear()
instantane._ouvrir_app = lambda nom: journal.append(("ouvrir", nom)) or (nom != "Blender")
journal.clear()
verifier("1re étape ratée : None", instantane.executer(reconnaitre("ouvre blender puis descends")), None)
verifier("…et rien d'autre n'est joué", journal, [("ouvrir", "Blender")])
journal.clear()
dit = instantane.executer(reconnaitre("descends puis ouvre blender puis colle"))
verifier("étape 2 ratée : il le dit", dit, "Je me suis arrêté à l'étape 2 : ça n'a pas marché.")
verifier("…et la 3e n'est pas jouée", [j[0] for j in journal], ["defiler", "ouvrir"])
instantane._ouvrir_app = lambda nom: journal.append(("ouvrir", nom)) or (nom != "Inconnu")

# ── cliquer sur un mot vu à l'écran (vision.py) ──
verifier("clique sur Connexion", reconnaitre("Clique sur Connexion."), Action("clic", "connexion", ""))
verifier("appuie sur le bouton", reconnaitre("appuie sur le bouton Plus tard").valeur, "plus tard")
verifier("sélectionne l'onglet", reconnaitre("sélectionne l'onglet Réglages").valeur, "reglages")
verifier("clic sur", genre("clic sur paramètres"), "clic")
verifier("envoyer : Claude", genre("clique sur envoyer"), None)
verifier("payer : Claude", genre("appuie sur le bouton payer maintenant"), None)
verifier("supprimer : Claude", genre("clique sur supprimer le compte"), None)
verifier("s'abonner : Claude", genre("appuie sur le bouton s'abonner"), None)
verifier("confirmer : Claude", genre("clique sur confirmer"), None)
verifier("« clique là » : là où est la souris", [genre(t) for t in ("clique là", "clique ici", "appuie dessus")],
         ["clic_ici"] * 3)
verifier("« ouvre la vidéo de Picaré » : un clic sur le titre", (genre("ouvre la vidéo de Picaré"),
                                                              reconnaitre("ouvre la vidéo de Picaré").valeur),
         ("clic", "picare"))
verifier("« clique sur la vidéo de … » : sans « la vidéo de »", reconnaitre("clique sur la vidéo de Picaré").valeur,
         "picare")
verifier("« appuie » tout seul (phrase coupée) : pas de clic au hasard", genre("est-ce que tu peux appuyer"), None)
verifier("« ouvre Safari » reste une app", genre("ouvre Safari"), "ouvrir")
verifier("une touche n'est pas un mot", genre("appuie sur entrée"), None)
verifier("« la touche » : pas un mot", genre("appuie sur la touche espace"), None)
verifier("trop long : Claude", genre("clique sur le lien qui parle de la recette de ma grand-mère hier"), None)
verifier("« clique » seul : rien", genre("clique"), None)
clics = []
ecran_faux = {"continuer": "Continuer et payer"}


apps_faux = {"conversation": "Messages"}  # le texte vu dans une fenêtre Messages (derrière Safari, par exemple)


def faux_clic(cible, depuis=None, patience=1.5, interdit=None, app_interdite=None):
    clics.append((cible, depuis is not None, patience))
    if cible == "absent":
        return None
    vu = ecran_faux.get(cible, cible)
    if interdit is not None and interdit(vu):
        raise vision.Refuse(vu)
    if app_interdite is not None and app_interdite(app := apps_faux.get(cible, "Safari")):
        raise vision.Refuse(vu, app)
    return vision.Texte(vu, 0, 0, 10, 10)


vision.cliquer_sur = faux_clic
verifier("le clic réussi ne dit rien", instantane.executer(reconnaitre("clique sur connexion")), "")
verifier("…patience courte seul", clics[-1], ("connexion", False, instantane.PATIENCE_CLIC_S))
verifier("mot introuvable : Claude reprend", instantane.executer(reconnaitre("clique sur absent")), None)
verifier("le bouton trouvé engage (« Continuer et payer ») : Claude reprend",
         instantane.executer(reconnaitre("clique sur continuer")), None)
verifier("engage : le texte du bouton compte", instantane.engage("Continuer et payer"), True)
verifier("engage : dire oui à une demande aussi (Autoriser, OK, Oui)",
         [instantane.engage(b) for b in ("Autoriser", "Allow", "OK", "Oui", "Approuver", "Facebook", "Okinawa")],
         [True, True, True, True, True, False, False])
verifier("le texte est dans Messages (pas l'app devant) : Claude reprend",
         instantane.executer(reconnaitre("clique sur conversation")), None)
vrai_cliquer, vision.cliquer = vision.cliquer, lambda x, y: clics.append(("ici", x, y)) or True
vrai_app_au_point, vision.app_au_point = vision.app_au_point, lambda x, y: "Safari"
verifier("« clique là » : un clic sous la souris, sans rien chercher",
         (instantane.executer(reconnaitre("clique là")), clics[-1]), ("", ("ici", 100.0, 100.0)))
avant = len(clics)
for app in ("Messages", "Terminal", "SecurityAgent", ""):
    vision.app_au_point = lambda x, y, a=app: a
    verifier(f"« clique là » sur {app or 'une app inconnue'} : pas de clic, Claude reprend",
             instantane.executer(reconnaitre("clique là")), None)
verifier("…aucun clic fait", len(clics), avant)
vision.cliquer, vision.app_au_point = vrai_cliquer, vrai_app_au_point
verifier("…pas un bouton anodin", instantane.engage("Connexion"), False)
a = reconnaitre("va sur youtube puis clique sur connexion")
verifier("ouvrir puis cliquer : une suite", [e.genre for e in a.valeur], ["site", "clic"])
instantane._ouvrir_site = lambda url: journal.append(("site", url)) or True
journal.clear()
verifier("la suite clique après la page", instantane.executer(a), "")
verifier("…sur une image d'après la page, avec plus de patience", clics[-1],
         ("connexion", True, instantane.PATIENCE_CLIC_SUITE_S))
bouge = iter([(100.0, 100.0)] * 3 + [(400.0, 300.0)])  # après 1, avant 2, après 2… et avant 3 elle a bougé
vision.souris = lambda: next(bouge)
journal.clear()
dit = instantane.executer(reconnaitre("descends puis descends puis colle"))
verifier("tu prends la souris : il s'arrête", dit, "Je te laisse la main.")
verifier("…après la 2e étape seulement", [j[0] for j in journal], ["defiler", "defiler"])
vision.souris = lambda: None  # position inconnue : il ne s'arrête pas pour rien
journal.clear()
instantane.executer(reconnaitre("descends puis descends"))
verifier("souris illisible : la suite continue", len(journal), 2)
vision.souris = lambda: (100.0, 100.0)

# ── le réglage ──
config.INSTANTANE = False
verifier("JERVIS_INSTANTANE=non : tout à Claude", instantane.demande("descends"), None)
config.INSTANTANE = True
verifier("réglage actif", instantane.demande("descends") is not None, True)

# ── les vrais appels CoreGraphics existent (sans rien envoyer) ──
cg, cf = instantane._quartz()
e = cg.CGEventCreateScrollWheelEvent2(None, 0, 1, -10, 0, 0)
verifier("l'événement de molette se crée", bool(e), True)
if e:
    cf.CFRelease(e)
e = cg.CGEventCreateKeyboardEvent(None, TOUCHES["c"], True)
verifier("l'événement de clavier se crée", bool(e), True)
if e:
    cg.CGEventSetFlags(e, CMD)
    cf.CFRelease(e)

# --- Ce qui attend un geste de toi (attente.py) ---
for dit, attendu in (("montre-moi le captcha", "captcha"), ("Va sur le CAPTCHA", "captcha"), ("captcha suivant", "captcha"),
                     ("montre la page qui m'attend", ""), ("ouvre la page du mot de passe", "connexion"),
                     ("qu'est-ce qui m'attend ?", None), ("qu'est-ce qui te bloque ?", None),
                     ("est-ce qu'il y a un captcha en attente", None)):
    a = reconnaitre(dit)
    verifier(f"attente : « {dit} »", a and (a.genre, a.valeur), ("attente", attendu))
for dit in ("qu'est-ce qui m'attend demain", "résous le captcha", "passe le captcha", "c'est quoi un captcha"):
    a = reconnaitre(dit)
    verifier(f"pas une attente : « {dit} »", bool(a and a.genre == "attente"), False)

print(f"\n{'✅' if not echecs else '❌'} instantané : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
