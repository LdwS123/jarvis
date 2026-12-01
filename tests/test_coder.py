"""L'atelier du tableau de bord (le bouton « Coder », coder.py) : le projet du moment (le dernier dossier de Cursor),
tes projets récents, l'ouvrir dans l'éditeur, le terminal, le Finder, Claude Code ou sur GitHub, tes serveurs de dev
(les ouvrir, les arrêter), et les routes /coder du tableau (ouvrir sur l'écran du Mac : seulement devant le Mac).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_coder.py

Rien ne touche au vrai Mac : un faux dossier personnel (le storage.json de Cursor, des dépôts), et git, lsof, ps,
open et kill sont remplacés par des faux qui notent ce qu'on leur demande.
"""

import http.client
import json
import os
import pathlib
import shlex
import socket
import tempfile
import threading
import types
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

os.environ.setdefault("JERVIS_REGLAGES", "non")
from jervis import coder, config, dev, poche, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


# --- Un faux dossier personnel : des dépôts, un worktree, le storage.json de Cursor et de VS Code ----------------
dossier = Path(tempfile.mkdtemp(prefix="jervis-coder-")).resolve()
maison = dossier / "maison"
pathlib.Path.home = classmethod(lambda cls: maison)  # coder et dev lisent Path.home() à chaque appel
tempfile.tempdir = str(dossier / "tmp")               # le .command de Claude Code s'écrit ici
(dossier / "tmp").mkdir()
code = maison / "mes projets"                         # (une espace : les chemins doivent être bien protégés)
alpha, beta, delta = code / "alpha", code / "beta", code / "delta"
beta_wt = code / "beta-wt"
for d in (alpha / ".git", alpha / "mon dossier", beta / ".git", delta / ".git", beta_wt):
    d.mkdir(parents=True)
(beta_wt / ".git").write_text("gitdir: ../beta/.git/worktrees/beta-wt\n")  # un worktree : son .git est un fichier
maison_git = maison / ".git"
maison_git.mkdir()  # un dépôt à la racine du dossier personnel (des dotfiles) : jamais un projet


def uri(chemin: Path) -> str:
    return chemin.as_uri()


support = maison / "Library" / "Application Support"
for app, fenetres in {
    "Cursor": {"lastActiveWindow": {"folder": uri(alpha / "mon dossier")},
               "openedWindows": [{"folder": "vscode-remote://ssh-remote+serveur/home/moi/x"},  # distant : ignoré
                                 {"folder": uri(code / "gamma")},                             # disparu : ignoré
                                 {"folder": uri(alpha / "mon dossier")}, {"rien": True}, "pas un objet"]},
    "Code": {"openedWindows": [{"folder": uri(beta)}]},
}.items():
    (support / app / "User" / "globalStorage").mkdir(parents=True)
    (support / app / "User" / "globalStorage" / "storage.json").write_text(json.dumps({"windowsState": fenetres}))

dev.trouver_depots = lambda *a, **k: [beta_wt, beta, delta, maison]
apps = dossier / "Applications"
apps.mkdir()
coder._DOSSIERS_APPS = (apps,)

# --- Les faux : git, lsof, ps, open, kill -------------------------------------------------------------------------
appels: list[tuple[str, ...]] = []
lances: list[list[str]] = []
tues: list[int] = []
faux = {"lancer": True, "tuer": None, "origin": "git@github.com:moi/alpha.git\n"}
LSOF_ECOUTE = "\n".join([
    "p101", "cnode", "n*:3000", "n[::1]:3000",            # deux adresses, un seul port
    "p606", "cnode", "n*:3000",                           # un second pid sur le même port
    "p202", "cPython", "n127.0.0.1:8000",
    "p303", "cControlCe", "n*:5000",                      # AirPlay de macOS : pas à lui
    "p505", "cpostgres", "n*:5432",                       # une app : pas à lui
    "p404", "cnode", "n*:55000",                          # un port éphémère : pas un serveur de dev
    "p707", "cPython", f"n127.0.0.1:{config.TABLEAU_PORT}",  # son propre tableau de bord
]) + "\n"
PS = ("101 /usr/local/bin/node\n606 node\n202 /usr/bin/python3\n303 /System/Library/CoreServices/ControlCenter\n"
      "505 /Applications/Postgres.app/Contents/MacOS/postgres\n707 /usr/bin/python3\n")
LSOF_CWD = f"p101\nfcwd\nn{alpha}\np606\nfcwd\nn{alpha}\np202\nfcwd\nn{delta}/api\n"
STATUS = ("# branch.oid 0123abc\n# branch.head feat/paiement\n# branch.upstream origin/feat/paiement\n"
          "# branch.ab +2 -1\n1 .M N... 100644 100644 100644 a b src/app.py\n1 M. N... 100644 100644 100644 a b x.py\n"
          "u UU N... 100644 100644 100644 100644 a b c conflit.py\n? nouveau.txt\n")


def fausse_sortie(*commande: str) -> str:
    appels.append(commande)
    if "-sTCP:LISTEN" in commande:
        return LSOF_ECOUTE
    if commande[0] == "/bin/ps":
        return PS
    if "cwd" in commande:
        return LSOF_CWD
    if "remote" in commande:
        return faux["origin"]
    if "status" in commande:
        return STATUS
    return ""


def faux_lancer(commande: list[str]) -> bool:
    lances.append(commande)
    return faux["lancer"]


def faux_tuer(pid: int):
    tues.append(pid)
    return faux["tuer"]


coder.SORTIE, coder.LANCER, coder.TUER = fausse_sortie, faux_lancer, faux_tuer
dev.binaire = lambda nom: "/opt/outils/claude code" if nom == "claude" else None
config.EDITEUR = "Cursor"

# --- Le projet du moment ------------------------------------------------------------------------------------------
verifier("cursor : le dernier dossier d'abord, puis VS Code ; ni distant ni disparu ni en double",
         coder.dossiers_editeur(), [alpha / "mon dossier", beta])
verifier("projets : Cursor (ramené à la racine du dépôt), puis tes dépôts ; sans worktree, sans ton dossier perso",
         coder.projets(), [alpha, beta, delta])
verifier("projets : n au plus", coder.projets(2), [alpha, beta])
verifier("projet du moment : le dossier de Cursor", coder.projet_du_moment(), alpha)
verifier("choisir : un dossier qui n'est pas un de tes projets → refusé", coder.choisir("/etc"), False)
verifier("choisir : un worktree n'est pas dans la liste → refusé", coder.choisir(str(beta_wt)), False)
verifier("choisir : refusé, il suit toujours Cursor", coder.projet_du_moment(), alpha)
verifier("choisir : un de tes projets", (coder.choisir(str(delta)), coder.projet_du_moment()), (True, delta))
verifier("choisir : « » → il suit de nouveau Cursor", (coder.choisir(""), coder.projet_du_moment()), (True, alpha))

# --- Les apps qui l'ouvrent -----------------------------------------------------------------------------------
verifier("éditeur : Cursor par défaut", coder.editeur(), "Cursor")
config.EDITEUR = "vscode"
verifier("éditeur : JERVIS_EDITEUR=vscode → Visual Studio Code", coder.editeur(), "Visual Studio Code")
config.EDITEUR = "Cursor"
verifier("terminal : Terminal quand rien d'autre n'est installé", coder.terminal(), "Terminal")
(apps / "Warp.app").mkdir()
verifier("terminal : Warp s'il est installé", coder.terminal(), "Warp")
(apps / "iTerm.app").mkdir()
verifier("terminal : iTerm d'abord", coder.terminal(), "iTerm")
verifier("claude : trouvé", coder.claude(), "/opt/outils/claude code")

# --- Les boutons « Ouvrir » -----------------------------------------------------------------------------------
ok, message = coder.ouvrir("editeur")
verifier("ouvrir : l'éditeur", (ok, lances[-1]), (True, ["/usr/bin/open", "-a", "Cursor", str(alpha)]))
verifier("ouvrir : le message dit quoi", message, "alpha s'ouvre dans Cursor.")
verifier("ouvrir : le terminal", (coder.ouvrir("terminal")[0], lances[-1]),
         (True, ["/usr/bin/open", "-a", "iTerm", str(alpha)]))
verifier("ouvrir : le Finder", (coder.ouvrir("finder")[0], lances[-1]), (True, ["/usr/bin/open", str(alpha)]))
ok, message = coder.ouvrir("claude")
script = Path(tempfile.gettempdir()) / "steve-claude-code.command"
verifier("ouvrir : Claude Code par un .command que Terminal lance", (ok, lances[-1]),
         (True, ["/usr/bin/open", "-a", "Terminal", str(script)]))
verifier("ouvrir : le .command va dans le projet (chemins protégés) et lance claude",
         script.read_text(encoding="utf-8"),
         f"#!/bin/zsh -l\ncd -- {shlex.quote(str(alpha))} && exec {shlex.quote('/opt/outils/claude code')}\n")
verifier("ouvrir : le .command n'est lisible que par toi", script.stat().st_mode & 0o777, 0o700)
verifier("ouvrir : GitHub", (coder.ouvrir("github")[0], lances[-1]),
         (True, ["/usr/bin/open", "https://github.com/moi/alpha"]))
avant = sum("remote" in a for a in appels)
coder.ouvrir("github")
verifier("github : l'adresse est gardée deux minutes (git n'est pas relancé)",
         sum("remote" in a for a in appels) - avant, 0)
n = len(lances)
verifier("ouvrir : autre chose → refusé, rien ne s'ouvre", (coder.ouvrir("rm -rf")[0], len(lances)), (False, n))
faux["lancer"] = False
ok, message = coder.ouvrir("editeur")
verifier("ouvrir : l'app ne s'ouvre pas → il le dit, avec le réglage", (ok, "JERVIS_EDITEUR" in message), (False, True))
faux["lancer"] = True
coder._github.clear()
faux["origin"] = "https://gitlab.com/moi/alpha.git\n"
verifier("github : pas sur github.com → il le dit", coder.ouvrir("github")[0], False)
faux["origin"] = "git@github.com:moi/alpha.git\n"
coder._github.clear()
dev_binaire = dev.binaire
dev.binaire = lambda nom: None
verifier("claude : pas installé → il le dit", coder.ouvrir("claude")[0], False)
dev.binaire = dev_binaire
vrais_projets = coder.projets
coder.projets = lambda n=coder.PROJETS_MAX: []
n = len(lances)
ok, message = coder.ouvrir("editeur")
verifier("ouvrir : aucun projet → il le dit, rien ne s'ouvre", (ok, "JERVIS_PROJETS" in message, len(lances)),
         (False, True, n))
verifier("etat : aucun projet", (coder.etat()["projet"], coder.etat()["choisi"]), (None, False))
coder.projets = vrais_projets

# --- Tes serveurs de dev --------------------------------------------------------------------------------------
verifier("serveurs : un par port ; ni AirPlay, ni une app, ni lui-même, ni les ports éphémères", coder.serveurs(),
         [{"port": 3000, "commande": "node", "pids": [101, 606], "projet": "alpha"},
          {"port": 8000, "commande": "Python", "pids": [202], "projet": "delta"}])
n = len(lances)
verifier("ouvrir un port : un port qui n'est pas listé → refusé", (coder.ouvrir_port(5000)[0], len(lances)), (False, n))
verifier("ouvrir un port : localhost dans le navigateur", (coder.ouvrir_port(8000)[0], lances[-1]),
         (True, ["/usr/bin/open", "http://localhost:8000/"]))
verifier("arrêter : rien sur ce port → refusé", (coder.arreter(9999)[0], tues), (False, []))
verifier("arrêter : AirPlay n'est pas dans la liste → il n'y touche pas", (coder.arreter(5000)[0], tues), (False, []))
verifier("arrêter : son propre tableau → il n'y touche pas", (coder.arreter(config.TABLEAU_PORT)[0], tues), (False, []))
ok, message = coder.arreter(3000)
verifier("arrêter : SIGTERM à chaque pid du port", (ok, tues, message), (True, [101, 606], "node s'arrête (port 3000)."))
tues.clear()
faux["tuer"] = "il n'est pas à toi"
ok, message = coder.arreter(8000)
verifier("arrêter : pas à toi → il le dit", (ok, "pas à toi" in message), (False, True))
faux["tuer"] = None
tues.clear()

# --- Ce que la page reçoit, et le cache -----------------------------------------------------------------------
e = coder.etat()
verifier("etat : le projet, son chemin montré depuis ~, GitHub",
         {k: e["projet"][k] for k in ("nom", "chemin", "montre", "github")},
         {"nom": "alpha", "chemin": str(alpha), "montre": "~/mes projets/alpha", "github": "https://github.com/moi/alpha"})
verifier("etat : son état git", e["projet"]["git"],
         {"branche": "feat/paiement", "modifies": 2, "nouveaux": 1, "conflits": 1, "avance": 2, "retard": 1})
verifier("etat : il suit Cursor (rien de choisi)", e["choisi"], False)
verifier("etat : les projets récents", [p["nom"] for p in e["projets"]], ["alpha", "beta", "delta"])
verifier("etat : les apps", (e["editeur"], e["terminal"], e["claude"]), ("Cursor", "iTerm", True))
verifier("etat : les serveurs", [s["port"] for s in e["serveurs"]], [3000, 8000])
coder.choisir(str(beta))
verifier("etat : un projet choisi", (coder.etat()["projet"]["nom"], coder.etat()["choisi"]), ("beta", True))
coder.choisir("")
json.dumps(coder.etat())  # la page le reçoit en JSON : pas un Path qui traîne

vrai_etat, calculs = coder.etat, []
coder.etat = lambda: calculs.append(1) or {"n": len(calculs)}
coder.oublier()
coder.etat_garde()
coder.etat_garde()
verifier("cache : deux demandes de suite → un seul calcul", len(calculs), 1)
coder.etat_garde(frais=True)
verifier("cache : frais=1 → recalculé", len(calculs), 2)
coder.oublier()
verifier("cache : après un bouton → recalculé", (coder.etat_garde()["n"], len(calculs)), (3, 3))
coder.etat = vrai_etat
coder.oublier()

# --- La page ------------------------------------------------------------------------------------------------------
page = tableau.PAGE.read_text(encoding="utf-8")
for morceau in ('data-action="atelier"', 'id="atelier"', 'id="fermer-atelier"', 'data-ouvrir="editeur"',
                'data-ouvrir="claude"', 'data-ouvrir="terminal"', 'data-ouvrir="finder"', 'data-ouvrir="github"',
                'id="a-serveurs"', 'id="a-projets"', '`/coder/arreter/${s.port}`', '`/coder/port/${s.port}`',
                '"/coder/projet"', '`/coder/ouvrir/${b.dataset.ouvrir}`',
                'if (bouton.dataset.action === "atelier") return ouvrirAtelier(bouton);',
                ':root[data-distant="oui"] .atelier .ici { display: none; }'):
    verifier(f"page : {morceau}", morceau in page, True)
verifier("page : le bouton Coder vient après Ma journée",
         page.index('data-action="journee"') < page.index('data-action="atelier"'), True)

# --- Les routes du tableau : ouvrir sur l'écran du Mac, seulement devant le Mac -------------------------------
with socket.socket() as s:
    try:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    except OSError:
        port = None
ecran = tableau.Tableau(types.SimpleNamespace(nom="veille", oreilles=None), {}, journal=dossier / "jervis.log")
if port is None or not ecran.demarrer(port):
    print("   (serveur non testé : impossible d'ouvrir un port ici)")
else:
    TEL = "mon-mac.tail1234.ts.net"
    poche.vient_du_telephone = lambda hote: hote == TEL
    poche.connu = lambda cookie: True

    def demander(methode: str, chemin: str, corps: dict | None = None, telephone: bool = False, jeton: bool = True):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        entetes = {"Host": TEL if telephone else f"127.0.0.1:{port}", "Content-Type": "application/json"}
        if jeton:
            entetes["X-Jeton"] = ecran.jeton
        c.request(methode, chemin, body=json.dumps(corps).encode() if corps is not None else None, headers=entetes)
        r = c.getresponse()
        lu = r.read()
        c.close()
        return r.status, (json.loads(lu) if lu and r.getheader("Content-Type", "").startswith("application/json") else lu)

    verifier("serveur : /coder sans jeton → refusé", demander("GET", "/coder", jeton=False)[0], 403)
    statut, lu = demander("GET", "/coder?frais=1")
    verifier("serveur : /coder → l'atelier", (statut, lu["projet"]["nom"], [s["port"] for s in lu["serveurs"]]),
             (200, "alpha", [3000, 8000]))
    verifier("serveur : /coder depuis ton téléphone aussi", demander("GET", "/coder", telephone=True)[0], 200)
    n = len(lances)
    verifier("serveur : ouvrir sans jeton → refusé", (demander("POST", "/coder/ouvrir/editeur", {}, jeton=False)[0],
                                                       len(lances)), (403, n))
    verifier("serveur : ouvrir depuis ton téléphone → refusé, rien ne s'ouvre sur le Mac",
             (demander("POST", "/coder/ouvrir/editeur", {}, telephone=True)[0], len(lances)), (403, n))
    verifier("serveur : ouvrir un port depuis ton téléphone → refusé",
             (demander("POST", "/coder/port/8000", {}, telephone=True)[0], len(lances)), (403, n))
    statut, lu = demander("POST", "/coder/ouvrir/editeur", {})
    verifier("serveur : ouvrir devant le Mac", (statut, lu["ok"], lances[-1]),
             (200, True, ["/usr/bin/open", "-a", "Cursor", str(alpha)]))
    verifier("serveur : autre chose qu'une des cinq apps → pas de route",
             demander("POST", "/coder/ouvrir/calculette", {})[0] in (403, 404), True)
    statut, lu = demander("POST", "/coder/arreter/3000", {}, telephone=True)
    verifier("serveur : arrêter un serveur marche depuis ton téléphone", (statut, lu["ok"], tues),
             (200, True, [101, 606]))
    verifier("serveur : choisir un dossier qui n'est pas un projet → 404",
             demander("POST", "/coder/projet", {"chemin": "/etc"})[0], 404)
    verifier("serveur : choisir un projet → 204", demander("POST", "/coder/projet", {"chemin": str(delta)})[0], 204)
    verifier("serveur : la page voit le projet choisi", demander("GET", "/coder")[1]["projet"]["nom"], "delta")
    verifier("serveur : « » → il suit Cursor", demander("POST", "/coder/projet", {"chemin": ""}, telephone=True)[0], 204)

print(f"\n{'✅' if not echecs else '❌'} atelier : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
