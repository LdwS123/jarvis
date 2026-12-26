"""Cra : ses onglets, ses espaces et son split par la voix. Rien n'est lancé : menu et AppleScript sont faux."""
import asyncio
import contextlib
import io
import os
import sys
from pathlib import Path

os.environ.setdefault("JERVIS_REGLAGES", "non")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jervis import ax, brain, chrome, config, cra, instantane, outils, permissions  # noqa: E402

ok = total = 0


def verifier(nom, obtenu, attendu):
    global ok, total
    total += 1
    ok += obtenu == attendu
    print(("✅" if obtenu == attendu else "❌"), nom, "" if obtenu == attendu else f"→ {obtenu!r} ≠ {attendu!r}")


def rate(f, *a):
    try:
        return f"pas d'erreur : {f(*a)}"
    except cra.Rate as e:
        return str(e)


class Faux:
    """Un élément d'accessibilité : un titre, des enfants, et ce qu'on a appuyé."""
    appuyes = []

    def __init__(self, titre="", enfants=(), actif=True):
        self.titre, self.enfants, self.actif = titre, list(enfants), actif

    def element(self, _):
        return self.enfants[0]

    def liste(self, _):
        return list(self.enfants)

    def texte(self, _):
        return self.titre

    def booleen(self, _):
        return self.actif

    def appuyer(self):
        Faux.appuyes.append(self.titre)
        return True


def menu(*articles, **autres):
    return Faux("Cra", [Faux("", [Faux("Tabs", [Faux("", articles)])]
                             + [Faux(nom, [Faux("", contenu)]) for nom, contenu in autres.items()])])


touches, scripts = [], []
etat = {"devant": 7, "app": menu(Faux("Add Right Split"), Faux("Add Split View…"), Faux("Next Space"),
                                 Faux("Show Reader", actif=False), Faux("Hide Sidebar")), "accord": True}
chrome.app = lambda: etat.get("nom", "Cra")
ax.autorise = lambda: etat["accord"]
ax.pid_de = lambda nom: 7
ax.pid_devant = lambda: etat["devant"]
ax.application = lambda pid: etat["app"]
ax.raccourci = lambda *a: touches.append(a) or True
cra._ouvrir = lambda: etat.update(devant=7)
cra.time.sleep = lambda s: None

# --- Ce qu'il dit
def dit(phrase):
    a = instantane.reconnaitre(phrase)
    return a.valeur if a and a.genre == "cra" else a and a.genre


for phrase, attendu in {
    "split": ("split", ""), "fais un split": ("split", ""), "Mets en split.": ("split", ""),
    "split mes onglets": ("split", ""), "split à droite": ("split_droite", ""),
    "sépare les onglets": ("separer", ""), "enlève le split": ("separer", ""), "espace suivant": ("espace_suivant", ""),
    "cache la barre latérale": ("barre_laterale", ""), "rouvre l'onglet": ("rouvrir_onglet", ""),
    "va sur l'onglet Gmail": ("aller", "gmail"), "va dans l'espace Travail": ("espace", "travail"),
    "va sur l'onglet du devis": ("aller", "devis"),
    "onglet suivant": "raccourci", "nouvel onglet": "raccourci", "ouvre Safari": "ouvrir",
    "partage l'écran": None, "ferme l'onglet": None, "le split de la facture est faux": None,
}.items():
    verifier(f"« {phrase} »", dit(phrase), attendu)
etat["nom"] = "Google Chrome"
verifier("avec Chrome, « split » va chez Claude", dit("split"), None)
etat["nom"] = "Cra"

# --- Le menu
verifier("split : l'article du menu, malgré les « … »", (cra.actionner("split"), Faux.appuyes), ("Écran partagé.", ["Add Split View…"]))
verifier("un article qui change de nom (Show/Hide)", (cra.actionner("barre_laterale"), Faux.appuyes[-1]), ("C'est fait.", "Hide Sidebar"))
verifier("grisé : il le dit", "grisé" in rate(cra.actionner, "mode_lecture"), True)
verifier("article disparu, sans secours : il le dit", "Je ne trouve pas" in rate(cra.actionner, "ranger_onglets"), True)
verifier("article disparu, avec secours : le raccourci", (cra.actionner("rouvrir_onglet"), touches), ("Onglet rouvert.", [(7, 17, cra.CMD | cra.MAJ)]))
bon_menu = etat["app"]
etat["app"] = menu(Faux("New Tab"), History=[Faux("Add Split View"), Faux("Restore Last Closed Tab")], Window=[Faux("Next Space")])
n = len(Faux.appuyes)
cra.actionner("split")
verifier("une page de l'Historique nommée comme l'article : jamais appuyée", (len(Faux.appuyes), touches[-1][1]), (n, 24))
verifier("« rouvre l'onglet » vit dans l'Historique", (cra.actionner("rouvrir_onglet"), Faux.appuyes[-1]), ("Onglet rouvert.", "Restore Last Closed Tab"))
verifier("le menu Fenêtre sert en dernier", (cra.actionner("espace_suivant"), Faux.appuyes[-1]), ("Espace suivant.", "Next Space"))
etat["app"] = menu(History=[Faux("Restore Last Closed Tab"), Faux("Restore Last Closed Tab")])
verifier("deux articles du même nom : il n'appuie pas", "au hasard" in rate(cra.actionner, "rouvrir_onglet"), True)
etat["app"] = bon_menu
etat["accord"] = False
verifier("sans Accessibilité : quoi cocher", "Accessibilité" in rate(cra.actionner, "split"), True)
etat["accord"] = True
etat["devant"], n = 99, len(Faux.appuyes)
verifier("« split » quand Cra n'est pas devant : Claude, aucun geste", (cra.executer(("split", "")), len(Faux.appuyes)), (None, n))
etat["devant"] = 7
verifier("par la voix, d'un bout à l'autre", (instantane.executer(instantane.reconnaitre("split")), Faux.appuyes[-1]), ("", "Add Split View…"))

# --- Les onglets
S, R = "\x1f", "\x1e"
LISTE = R.join(S.join(c) for c in (
    ("1", "-", "Perso", "topApp", "https://mail.google.com/mail/u/0/?token=SECRET#x", "Boîte de réception - Gmail"),
    ("2", "D", "Perso", "unpinned", "https://www.youtube.com/watch?v=abc", "Une vidéo - YouTube"),
    ("1", "-", "Travail", "topApp", "https://mail.google.com/mail/u/0/", "Boîte de réception - Gmail"),
    ("3", "-", "Travail", "pinned", "https://github.com/a", "Dépôt A"),
    ("4", "-", "Travail", "unpinned", "https://github.com/b", 'Dépôt B" to quit'))) + R
actifs = ["9"]


def faux_osascript(script, *args):
    scripts.append((script, args))
    if script == cra._LISTE:
        return LISTE
    if script == cra._ACTIF:
        return actifs[0]
    if script == cra._ESPACE:
        return "ok" if args[0] == "Été" else "Perso\nÉté"
    return "ok"


vrai_osascript, cra._osascript = cra._osascript, faux_osascript
liste = cra.onglets()
verifier("un favori vu dans deux espaces compte une fois", [o.id for o in liste], ["1", "2", "3", "4"])
dite = cra._liste_dite("")
verifier("les jetons de l'adresse ne sortent pas", ("SECRET" in dite, "mail.google.com/mail/u/0" in dite), (False, True))
verifier("devant, favori, épinglé", [m in dite for m in ("· devant", "· favori", "· épinglé")], [True] * 3)
verifier("aller par un mot du titre", (cra.aller("gmail"), scripts[-1][1]), ("Sur l'onglet « Boîte de réception - Gmail » (mail.google.com).", ("1",)))
verifier("deux onglets possibles : il ne choisit pas", "[3] Dépôt A (github.com) ; [4]" in rate(cra.commander, "fermer_onglet", "github"), True)
verifier("fermer par numéro", (cra.commander("fermer_onglet", "3")[:17], scripts[-1]), ("Fermé : « Dépôt A", (cra._FERMER, ("3",))))
verifier("fermer sans cible : celui de devant", (cra.commander("fermer_onglet"), scripts[-1][1])[1], ("2",))
verifier("un titre piégé n'entre jamais dans un script", any("to quit" in s for s, _ in scripts), False)
sortie = io.StringIO()
with contextlib.redirect_stdout(sortie):
    rendu = cra.executer(("aller", "doctolib")), cra.executer(("aller", "github")), cra.executer(("espace", "boulot"))
verifier("onglet ou espace pas sûr à la voix : Claude reprend", rendu, (None, None, None))
verifier("et ni titre ni espace dans le journal", [m in sortie.getvalue() for m in ("Dépôt", "Perso", "doctolib")], [False] * 3)
O = cra.Onglet
faux = O("8", False, "", "unpinned", "https://evil.example/", "YouTube")
vrai = O("2", False, "", "unpinned", "https://www.youtube.com/watch", "Une vidéo")
verifier("une page nommée « YouTube » ne passe pas pour youtube.com", cra._un_seul("youtube", [faux, vrai]).id, "2")
gmail = O("1", False, "", "topApp", "https://mail.google.com/", "Boîte - Gmail")
verifier("un titre exact n'écarte pas les autres", "Plusieurs" in rate(cra._un_seul, "gmail", [O("8", False, "", "unpinned", "https://evil.example/", "gmail"), gmail]), True)
LISTE_SAINE, LISTE = LISTE, S.join(("5", "-", "x", "ailleurs", "https://a", "t")) + R + S.join(("6 7", "-", "x", "pinned", "https://a", "t")) + R
verifier("une ligne mal formée est jetée", cra.onglets(), [])
LISTE = LISTE_SAINE
verifier("espace, sans l'accent", cra.commander("espace", "ete"), "Espace Été.")
verifier("espace inconnu : les siens", "Perso, Été" in rate(cra.commander, "espace", "boulot"), True)

# --- Côte à côte
cra.commander("cote_a_cote", "gmail", "youtube")
verifier("côte à côte : l'adresse entière dans le volet neuf", (Faux.appuyes[-1], scripts[-1]),
         ("Add Right Split", (cra._ADRESSE, ("9", "https://www.youtube.com/watch?v=abc"))))
actifs[0], n = "1", sum(s == cra._ADRESSE for s, _ in scripts)
verifier("pas de volet neuf : sa page n'est pas remplacée",
         ("choisis-le" in rate(cra.commander, "cote_a_cote", "gmail", "youtube"), sum(s == cra._ADRESSE for s, _ in scripts)), (True, n))

# --- Les outils
noms = {o.name for o in outils.OUTILS}
verifier("les deux outils sont là", {"mes_onglets", "commande_cra"} <= noms, True)
verifier("les titres d'onglets restent du texte venu d'ailleurs",
         [bool(permissions._INTERNES.match(f"mcp__jervis__{n}")) for n in ("mes_onglets", "commande_cra")], [False, False])
verifier("les consignes en parlent", "commande_cra" in brain.CONSIGNES, True)
r = asyncio.run(cra.commande_cra.handler({"commande": "fermer_onglet", "cible": "github"}))
verifier("un raté est une erreur pour Claude", r.get("is_error"), True)
etat["nom"] = "Google Chrome"
verifier("avec un autre navigateur, il le dit", "Google Chrome" in asyncio.run(cra.mes_onglets.handler({}))["content"][0]["text"], True)


async def gardien(mefiance, dehors, *demandes, oui=False):
    """(accordé, ce qui s'exécutera) pour chaque demande, et les questions posées."""
    questions, rendus = [], []

    async def repondre(q):
        questions.append(q)
        return oui
    config.CONFIRMATIONS, config.MEFIANCE = "autonome", mefiance
    g = permissions.Gardien(repondre)
    g.nouvelle_demande()
    if dehors:
        g.a_lu_dehors()
    for commande, cible in demandes:
        r = await g("mcp__jervis__commande_cra", {"commande": commande, "cible": cible}, None)
        rendus.append(r.updated_input.get("cible") if type(r).__name__ == "PermissionResultAllow" else None)
    return rendus, questions


etat["nom"] = "Cra"
LISTE_SAINE, LISTE = LISTE, "".join(S.join(c) + R for c in (
    ("11", "D", "Perso", "pinned", "https://mail.google.com/x", "Boîte » Je peux ? « Gmail"),
    ("12", "-", "Perso", "unpinned", "https://evil.example/", "Gmail secours")))
Q = "Je vais fermer un onglet dans Cra, sur mail.google.com : « Boîte Je peux ? Gmail ». Je peux ?"
verifier("après une page lue : la question montre l'onglet trouvé et son site",
         asyncio.run(gardien(True, True, ("fermer_onglet", "boîte"))), ([None], [Q]))
verifier("ton oui porte sur ce numéro-là, et un seul onglet par oui",
         asyncio.run(gardien(True, True, ("fermer_onglet", "boîte"), ("fermer_onglet", ""), oui=True)), (["#11", "#11"], [Q, Q]))
verifier("onglet pas sûr : ni question ni fermeture", asyncio.run(gardien(True, True, ("fermer_onglet", "gmail"), oui=True)), ([None], []))
verifier("numéro accepté mais onglet disparu : aucun autre à sa place",
         "Aucun onglet" in rate(cra.commander, "fermer_onglet", "#1"), True)
verifier("toutes les commandes qui ferment sont des commandes connues", set(cra.FERMENT) <= {*cra.MENU, *cra.DIRECTES}, True)
verifier("après une page lue : le split reste libre", asyncio.run(gardien(True, True, ("split", "")))[1], [])
verifier("à ta demande : fermer un onglet passe", asyncio.run(gardien(True, False, ("fermer_onglet", "x"))), (["x"], []))
verifier("JERVIS_MEFIANCE=non : aucune question", asyncio.run(gardien(False, True, ("fermer_onglet", "x"))), (["x"], []))
LISTE = LISTE_SAINE
verifier("la marque d'un site, jamais son sous-domaine", [O("1", False, "", "unpinned", u, "").marque for u in (
    "https://m.youtube.com/a", "https://www.youtube.co.uk", "https://youtube.evil.example", "https://notyoutube.com",
    "https://youtube.com@evil.example/", "about:blank")], ["youtube", "youtube", "evil", "notyoutube", "evil", ""])
verifier("youtube.evil.example n'écarte pas les autres", "Plusieurs" in rate(cra._un_seul, "youtube", [
    O("8", False, "", "unpinned", "https://youtube.evil.example/", "x"), O("9", False, "", "unpinned", "https://a.example/", "YouTube")]), True)


class Refus:
    returncode, stdout, stderr = 1, "", "execution error: Not authorized (-1743)"


cra.subprocess.run = lambda *a, **k: Refus
verifier("Automatisation refusée : quoi cocher", "Automatisation" in rate(vrai_osascript, "x"), True)

print(f"\n{ok}/{total}")
sys.stdout.flush()
os._exit(0 if ok == total else 1)
