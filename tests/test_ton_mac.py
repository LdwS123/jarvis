"""« Ton Mac » et « ＋ Nouveau » : rester éveillé, verrouiller, éteindre l'écran, le son et le volume, la musique, le
mode sombre, masquer les autres apps, éjecter les disques, voir
l'écran et le presse-papiers (eveil.py, tableau), Steve.app (outils/steve_app.swift), et une conversation neuve qui garde sa mémoire et le fil de la
précédente (brain, chat, tableau).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_ton_mac.py

Rien ne touche au vrai Mac : caffeinate, ps, pmset, osascript, defaults, pbcopy, pbpaste et screencapture sont remplacés par
des faux, eveil.json est écrit dans un dossier temporaire.
"""

import asyncio
import http.client
import json
import os
import socket
import tempfile
import threading
import time
import types
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

os.environ.setdefault("JERVIS_REGLAGES", "non")
from jervis import brain, chat, config, eveil, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


dossier = Path(tempfile.mkdtemp(prefix="jervis-ton-mac-"))
eveil.FICHIER = dossier / "eveil.json"

# --- Les faux : un Mac qui ne fait que noter ce qu'on lui demande -----------------------------------
lances: list[list[str]] = []
vivants: dict[int, str] = {}  # pid → nom du programme
tues: list[int] = []
commandes: list[tuple[str, ...]] = []
mac = {"muet": False, "osascript": True, "volume": 40, "lecteur": "", "lecture": "paused", "gestes": [],
       "presse": "", "image": b"\xff\xd8faux jpeg", "frappes": 0, "sombre": False, "masquer": 0, "disques": 2,
       "occupe": False}
prochain_pid = [4000]


def faux_lancer(commande: list[str]) -> int:
    prochain_pid[0] += 1
    lances.append(commande)
    vivants[prochain_pid[0]] = "/usr/bin/caffeinate"
    return prochain_pid[0]


def fausse_sortie(*commande: str) -> str:
    commandes.append(commande)
    if commande[:2] == ("ps", "-p"):
        return vivants.get(int(commande[2]), "") + "\n"
    if commande[:3] == ("defaults", "read", "-g"):
        return "Dark\n" if mac["sombre"] else ""   # en clair, la clé n'existe pas : rien sur la sortie
    if commande[0] == "osascript":
        if not mac["osascript"]:
            return ""
        script = commande[2]
        if "set dark mode to not dark mode" in script:
            mac["sombre"] = not mac["sombre"]
            return ""
        if "frontmost is false" in script:
            mac["masquer"] += 1
            return ""
        if script.startswith('tell application "Finder"'):
            assert "eject" in script and "ejectable is true" in script, script
            if mac["occupe"]:
                return ""   # le Finder refuse (un disque encore utilisé) : osascript finit en erreur
            n, mac["disques"] = mac["disques"], 0
            return f"{n}\n"
        if script == "output volume of (get volume settings)":
            return f"{mac['volume']}\n" if mac["volume"] is not None else "missing value\n"
        if script.startswith("set volume output volume "):
            mac["volume"] = int(script.rsplit(" ", 1)[1])
            return ""
        if "keystroke" in script:
            mac["frappes"] += 1
            return ""
        if script.startswith('if application "Spotify"'):
            return mac["lecteur"] + "\n"
        if script.startswith("run script"):
            assert f'tell application \\"{mac["lecteur"]}\\"' in script, script  # jamais une app fermée
            if "player state" in script:
                return mac["lecture"] + "\n"
            mac["gestes"].append(script.split(" to ", 1)[1].rstrip('"'))
            if "playpause" in script:
                mac["lecture"] = "playing" if mac["lecture"] != "playing" else "paused"
            return ""
        if script.startswith("set volume output muted"):
            mac["muet"] = script.endswith("true")
            return ""
        return "true\n" if mac["muet"] else "false\n"
    if commande[0] == "pbpaste":
        return mac["presse"]
    if commande[0] == "screencapture":
        if mac["image"]:
            Path(commande[-1]).write_bytes(mac["image"])
        return ""
    return ""


def fausse_entree(commande: list[str], texte: str) -> bool:
    commandes.append(tuple(commande))
    mac["presse"] = texte
    return True


def faux_tuer(pid: int) -> None:
    tues.append(pid)
    vivants.pop(pid, None)


eveil.LANCER, eveil.SORTIE, eveil.ENTREE, eveil.TUER = faux_lancer, fausse_sortie, fausse_entree, faux_tuer

# --- Rester éveillé -----------------------------------------------------------------------------------
config.EVEIL_HEURES = 0
verifier("éveil : éteint au départ", (eveil.etat()["eveille"], eveil.voulu()), (False, False))
verifier("éveil : un toucher l'allume", eveil.rester_eveille(), True)
verifier("éveil : caffeinate sans limite de temps", lances[-1], ["caffeinate", "-i", "-s", "-m"])
e = eveil.etat()
verifier("éveil : l'état le dit, depuis maintenant", (e["eveille"], abs(e["depuis"] - time.time()) < 5, e["jusqu_a"]),
         (True, True, None))
avant = len(commandes)
verifier("éveil : le menu le lit sans commande", (eveil.voulu(), len(commandes)), (True, avant))
verifier("éveil : le rallumer ne lance pas un 2e caffeinate", (eveil.rester_eveille(True), len(lances)), (True, 1))
pid = eveil._lire()["pid"]
verifier("éveil : un 2e toucher l'éteint", eveil.rester_eveille(), False)
verifier("éveil : caffeinate arrêté, choix noté", (tues, eveil.voulu(), eveil.etat()["eveille"]), ([pid], False, False))

config.EVEIL_HEURES = 2
eveil.rester_eveille(True)
e = eveil.etat()
verifier("éveil : JERVIS_EVEIL_HEURES=2 → caffeinate -t 7200", lances[-1], ["caffeinate", "-i", "-s", "-m", "-t", "7200"])
verifier("éveil : il dit jusqu'à quand", abs(e["jusqu_a"] - (time.time() + 7200)) < 5, True)

# caffeinate a fini tout seul (le Mac a redémarré) : au démarrage de Steve, on le relance pour le temps qui restait.
d = eveil._lire()
vivants.clear()
verifier("éveil : caffeinate mort → l'état dit éteint", eveil.etat()["eveille"], False)
depuis = d["depuis"] - 600
eveil._ecrire({**d, "depuis": depuis, "jusqu_a": time.time() + 3600})
verifier("reprendre : relancé après un redémarrage", eveil.reprendre(), True)
verifier("reprendre : pour le temps qui restait (~1 h)", 3590 <= int(lances[-1][-1]) <= 3600, True)
verifier("reprendre : « depuis » garde l'heure où tu l'as allumé", eveil.etat()["depuis"], depuis)
n = len(lances)
verifier("reprendre : déjà vivant → rien de plus", (eveil.reprendre(), len(lances)), (True, n))
vivants.clear()
eveil._ecrire({"voulu": True, "pid": 1, "depuis": time.time() - 9000, "jusqu_a": time.time() - 10})
verifier("reprendre : temps écoulé → il reste éteint", (eveil.reprendre(), eveil.voulu(), len(lances)), (False, False, n))
eveil._ecrire({"voulu": False})
verifier("reprendre : éteint → rien", (eveil.reprendre(), len(lances)), (False, n))
vivants[777] = "/bin/zsh"  # le numéro a été repris par un autre programme
eveil._ecrire({"voulu": True, "pid": 777, "depuis": time.time(), "jusqu_a": None})
verifier("éveil : un numéro réutilisé par un autre programme ne compte pas", eveil.etat()["eveille"], False)
eveil.rester_eveille(False)
verifier("éveil : l'éteindre ne tue jamais un autre programme", 777 in tues, False)
eveil.FICHIER.write_text("{pas du json", encoding="utf-8")
verifier("éveil : un eveil.json abîmé vaut éteint", (eveil.etat()["eveille"], eveil.reprendre()), (False, False))

# --- L'écran et le son --------------------------------------------------------------------------------
eveil.eteindre_ecran()
verifier("écran : pmset displaysleepnow", commandes[-1], ("pmset", "displaysleepnow"))
mac["muet"] = False
verifier("son : allumé", eveil.son_coupe(), False)
verifier("son : un toucher le coupe", (eveil.couper_son(), mac["muet"]), (True, True))
verifier("son : un 2e le rallume", (eveil.couper_son(), mac["muet"]), (False, False))
verifier("son : forcé coupé", eveil.couper_son(True), True)
mac["osascript"] = False
verifier("son : illisible → None, rien n'est changé", (eveil.son_coupe(), eveil.couper_son()), (None, None))
mac["osascript"] = True

# --- Verrouiller, le volume, la musique --------------------------------------------------------------
eveil.verrouiller()
verifier("verrouiller : ⌃⌘Q puis l'écran éteint", (mac["frappes"], commandes[-1]), (1, ("pmset", "displaysleepnow")))
mac["muet"], mac["volume"] = True, 40
verifier("volume : lu", eveil.volume(), 40)
verifier("volume : + monte de 10 et rallume le son", (eveil.changer_volume(10), mac["muet"]), (50, False))
verifier("volume : − baisse", eveil.changer_volume(-10), 40)
mac["muet"] = True
verifier("volume : − ne rallume pas le son", (eveil.changer_volume(-10), mac["muet"]), (30, True))
mac["volume"] = 95
verifier("volume : jamais au-dessus de 100", eveil.changer_volume(10), 100)
mac["volume"] = 4
verifier("volume : jamais sous 0", eveil.changer_volume(-10), 0)
mac["volume"] = None
verifier("volume : illisible → None, rien n'est changé", (eveil.volume(), eveil.changer_volume(10)), (None, None))
mac["volume"], mac["muet"] = 40, True  # comme avant ce bloc

mac["lecteur"] = ""
verifier("musique : aucune app ouverte → None", (eveil.musique_etat(), eveil.musique()), (None, None))
verifier("musique : … et on n'a rien demandé à une app fermée", mac["gestes"], [])
mac["lecteur"], mac["lecture"] = "Spotify", "paused"
verifier("musique : Spotify en pause", eveil.musique_etat(), {"appli": "Spotify", "etat": "en pause"})
verifier("musique : un toucher → lecture", eveil.musique(), {"appli": "Spotify", "etat": "en lecture"})
verifier("musique : morceau suivant", (eveil.musique("suivant")["etat"], mac["gestes"]),
         ("en lecture", ["playpause", "next track"]))
verifier("musique : un geste inconnu ne part pas", (eveil.musique("supprimer"), len(mac["gestes"])), (None, 2))
verifier("musique : morceau précédent", (eveil.musique("precedent")["etat"], mac["gestes"][-1]),
         ("en lecture", "previous track"))
mac["lecteur"], mac["lecture"] = "Music", "playing"
verifier("musique : l'app Musique, nommée en français", eveil.musique(), {"appli": "Musique", "etat": "en pause"})
mac["lecteur"] = ""

# --- Le mode sombre, masquer les autres, éjecter les disques -----------------------------------------
verifier("sombre : lu dans les préférences, sans osascript", (eveil.mode_sombre(), commandes[-1][0]), (False, "defaults"))
verifier("sombre : un toucher le passe en sombre", (eveil.basculer_mode_sombre(), mac["sombre"]), (True, True))
verifier("sombre : un 2e le repasse en clair", (eveil.basculer_mode_sombre(), mac["sombre"]), (False, False))
eveil.masquer_les_autres()
verifier("masquer : toutes les apps sauf celle de devant (rien n'est fermé)",
         (mac["masquer"], "quit" in commandes[-1][2]), (1, False))
verifier("éjecter : il dit combien il y en avait", (eveil.ejecter_disques(), mac["disques"]), (2, 0))
verifier("éjecter : plus rien à éjecter → 0", eveil.ejecter_disques(), 0)
mac["disques"], mac["occupe"] = 1, True
verifier("éjecter : un disque encore utilisé → None, il reste monté", (eveil.ejecter_disques(), mac["disques"]), (None, 1))
verifier("éjecter : jamais forcé", any("force" in " ".join(c) for c in commandes), False)
mac["disques"], mac["occupe"] = 2, False

# --- Le presse-papiers et l'écran -------------------------------------------------------------------
mac["presse"] = "https://exemple.org/café"
verifier("presse-papiers : lu", eveil.presse_papiers(), "https://exemple.org/café")
mac["presse"] = "x" * (eveil.PRESSE_MAX + 50)
verifier("presse-papiers : coupé à PRESSE_MAX", len(eveil.presse_papiers()), eveil.PRESSE_MAX)
verifier("presse-papiers : écrire", (eveil.vers_presse_papiers("code 4821"), mac["presse"], commandes[-1]),
         (True, "code 4821", ("pbcopy",)))
for nom, valeur in (("vide", ""), ("trop long", "x" * (eveil.PRESSE_MAX + 1)), ("pas du texte", ["a"])):
    verifier(f"presse-papiers : {nom} → refusé, rien n'est écrit", (eveil.vers_presse_papiers(valeur), mac["presse"]),
             (False, "code 4821"))
dossiers_avant = set(Path(tempfile.gettempdir()).glob("jervis-ecran-*"))
verifier("écran : la photo", eveil.capture_ecran(), mac["image"])
verifier("écran : sans bruit, l'écran principal, en JPEG",
         [c for c in commandes if c[0] == "screencapture"][-1][:5], ("screencapture", "-x", "-m", "-t", "jpg"))
verifier("écran : réduite (sips)", [c for c in commandes if c[0] == "sips"][-1][:3], ("sips", "-Z", str(eveil.CAPTURE_COTE)))
verifier("écran : rien ne reste sur le disque", set(Path(tempfile.gettempdir()).glob("jervis-ecran-*")) - dossiers_avant, set())
mac["image"] = b""
verifier("écran : rien de macOS → None", eveil.capture_ecran(), None)
mac["image"] = b"\xff\xd8faux jpeg"

# --- Le journal : « ＋ Nouveau » vide la colonne -------------------------------------------------------
P = config.PRENOM
lu = tableau.lire_journal(f"🧑 Toi : bonjour\n🤖 {P} : Salut.\n{chat.NOUVELLE_CONVERSATION}\n")
verifier("journal : après « Nouveau », la colonne est vide", lu["echanges"], [])
verifier("journal : … et dit que c'est une conversation neuve", lu.get("neuf"), True)
lu = tableau.lire_journal(f"🧑 Toi : bonjour\n{chat.NOUVELLE_CONVERSATION}\n🧑 Toi : la suite ?\n🤖 {P} : Voilà.\n")
verifier("journal : seuls les échanges d'après restent",
         [t["texte"] for t in lu["echanges"]], ["la suite ?", "Voilà."])
verifier("journal : plus « neuve » dès qu'on s'est reparlé", "neuf" in lu, False)
verifier("journal : en couleurs (\\033) aussi", tableau.lire_journal(f"\033[2m{chat.NOUVELLE_CONVERSATION}\033[0m\n").get("neuf"), True)
verifier("journal : sans marque, rien ne change", "neuf" in tableau.lire_journal(f"🧑 Toi : x\n"), False)

# --- Les boutons du tableau de bord ------------------------------------------------------------------
etat = types.SimpleNamespace(nom="veille", oreilles=None)
ecran = tableau.Tableau(etat, {}, journal=dossier / "jervis.log")
for nom in ("nouveau-chat", "eveil", "ecran", "son", "verrouiller", "volume-moins", "volume-plus", "musique",
            "musique-suivant", "musique-precedent", "sombre", "masquer", "ejecter"):
    verifier(f"tableau : le bouton « {nom} » existe", callable(ecran.action(nom)), True)
    verifier(f"tableau : « {nom} » marche depuis ton téléphone", nom in tableau.ACTIONS_DISTANTES, True)
for nom in ("memoire", "journal", "carnet", "reglages"):
    verifier(f"tableau : « {nom} » reste réservé au Mac", nom in tableau.ACTIONS_DISTANTES, False)
eveil._ecrire({"voulu": False})
verifier("tableau : « mac » dans ce que la page reçoit", ecran.instantane()["mac"],
         {"eveil": {"eveille": False, "depuis": None, "jusqu_a": None}, "son_coupe": True, "volume": 40, "musique": None,
          "sombre": False})
ecran.action("eveil")()
verifier("tableau : le bouton l'allume, la page le voit tout de suite", ecran.instantane()["mac"]["eveil"]["eveille"], True)
ecran.action("son")()
verifier("tableau : le bouton son", (mac["muet"], ecran.instantane()["mac"]["son_coupe"]), (False, False))
ecran.action("eveil")()
verifier("tableau : rééteint", ecran.instantane()["mac"]["eveil"]["eveille"], False)
ecran.action("volume-plus")()
verifier("tableau : + et la page voit le volume tout de suite", ecran.instantane()["mac"]["volume"], 50)
ecran.action("volume-moins")()
verifier("tableau : −", ecran.instantane()["mac"]["volume"], 40)
mac["lecteur"], mac["lecture"] = "Spotify", "paused"
ecran.action("musique")()
verifier("tableau : la musique", ecran.instantane()["mac"]["musique"], {"appli": "Spotify", "etat": "en lecture"})
mac["lecteur"] = ""
ecran.action("sombre")()
verifier("tableau : le mode sombre, la page le voit tout de suite", ecran.instantane()["mac"]["sombre"], True)
ecran.action("sombre")()
verifier("tableau : « nouveau-chat » quand il n'écoute pas encore → rien", ecran.action("nouveau-chat")(), False)

page = tableau.PAGE.read_text(encoding="utf-8")
for morceau in ('data-mac="eveil"', 'data-mac="ecran"', 'data-mac="son"', 'id="s-eveil"', 'id="s-ecran"', 'id="s-son"',
                'id="b-nouveau"', 'id="b-nouveau-salon"', '"/action/nouveau-chat"', "peindreMac(e);", 'id="message"',
                'data-mac="verrouiller"', 'data-mac="volume-moins"', 'data-mac="volume-plus"', 'data-mac="musique"',
                'data-mac="musique-suivant"', 'data-mac="musique-precedent"', 'data-mac="sombre"', 'id="s-sombre"',
                'data-mac="masquer"', 'data-mac="ejecter"', 'data-action="journee"',
                'if (bouton.dataset.action === "journee") return ouvrirJournee(bouton);', 'data-vue="ecran"', 'data-vue="presse"', 'id="vue-mac"', '"/capture"',
                '"/presse-papiers"', "URL.revokeObjectURL(imageMac)"):
    verifier(f"page : {morceau}", morceau in page, True)

# --- Le serveur : voir l'écran et le presse-papiers, seulement avec le jeton ------------------------------
with socket.socket() as s:
    try:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    except OSError:
        port = None
if port is None or not ecran.demarrer(port):
    print("   (serveur non testé : impossible d'ouvrir un port ici)")
else:
    def demander(methode: str, chemin: str, corps: bytes | None = None, **entetes: str):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        c.request(methode, chemin, body=corps, headers={"Host": f"127.0.0.1:{port}", **entetes})
        r = c.getresponse()
        lu = r.read()
        c.close()
        return r, lu

    jeton = {"X-Jeton": ecran.jeton}
    for chemin in ("/capture", "/presse-papiers"):
        verifier(f"serveur : {chemin} sans jeton → refusé", demander("GET", chemin)[0].status, 403)
        verifier(f"serveur : {chemin} d'un autre site → refusé",
                 demander("GET", chemin, Host="mechant.example", **jeton)[0].status, 403)
    r, lu = demander("GET", "/capture", **jeton)
    verifier("serveur : la photo de l'écran", (r.status, r.getheader("Content-Type"), r.getheader("Cache-Control"), lu),
             (200, "image/jpeg", "no-store", mac["image"]))
    mac["image"] = b""
    verifier("serveur : pas d'image → 503", demander("GET", "/capture", **jeton)[0].status, 503)
    mac["image"] = b"\xff\xd8faux jpeg"
    mac["presse"] = "bonjour"
    r, lu = demander("GET", "/presse-papiers", **jeton)
    verifier("serveur : lire le presse-papiers", (r.status, json.loads(lu)), (200, {"texte": "bonjour"}))
    verifier("serveur : écrire sans jeton → refusé",
             demander("POST", "/presse-papiers", json.dumps({"texte": "x"}).encode())[0].status, 403)
    r, _ = demander("POST", "/presse-papiers", json.dumps({"texte": "lien 🙂"}).encode(), **jeton)
    verifier("serveur : écrire dans le presse-papiers", (r.status, mac["presse"]), (204, "lien 🙂"))
    verifier("serveur : écrire du vide → 400",
             demander("POST", "/presse-papiers", json.dumps({"texte": ""}).encode(), **jeton)[0].status, 400)
    verifier("serveur : verrouiller avec le jeton", demander("POST", "/action/verrouiller", **jeton)[0].status, 204)

# --- « ＋ Nouveau » : chat → boucle de Steve → cerveau ------------------------------------------------
m = chat.Messagerie()
verifier("chat : débranché → faux", m.nouveau_chat(), False)
appels: list[str] = []
boucle = asyncio.new_event_loop()
threading.Thread(target=boucle.run_forever, daemon=True).start()
fait = threading.Event()


async def fausse_nouvelle() -> None:
    appels.append(threading.current_thread().name)
    fait.set()


m.brancher(boucle)
verifier("chat : branché mais sans cerveau → faux", m.nouveau_chat(), False)
m.nouvelle_conversation = fausse_nouvelle
verifier("chat : le bouton est reçu", m.nouveau_chat(), True)
verifier("chat : … et le cerveau appelé dans la boucle de Steve", (fait.wait(3), len(appels)), (True, 1))
derniere = m.depuis(0)["messages"][-1]
verifier("chat : une bulle te dit qu'il garde le fil", (derniere["qui"], "garde ma mémoire" in derniere["texte"]), ("info", True))
boucle.call_soon_threadsafe(boucle.stop)


async def cerveau_neuf() -> None:
    journal: list[str] = []
    efface: list[str] = []

    async def repartir(quand: str) -> str:
        efface.append(quand)
        return f"[rappel {quand}] "

    faux = types.SimpleNamespace(_verrou=asyncio.Lock(), _client=object(), _neuf=None, _neuf_fait=False,
                                 _reprise={"demande": "x"}, _journal=journal.append, _repartir_a_neuf=repartir)
    await brain.Cerveau.nouvelle_conversation(faux)
    verifier("cerveau : conversation effacée, le fil gardé pour ta prochaine demande",
             (efface, faux._neuf, faux._neuf_fait), (["dans la conversation d'avant"], "[rappel dans la conversation d'avant] ", True))
    verifier("cerveau : « continue » ne reprend plus la réponse d'avant", faux._reprise, None)
    verifier("cerveau : la marque dans le journal", journal, [chat.NOUVELLE_CONVERSATION])
    await brain.Cerveau.nouvelle_conversation(faux)
    verifier("cerveau : déjà neuve → pas de 2e /clear, le fil d'avant reste", (efface, faux._neuf),
             (["dans la conversation d'avant"], "[rappel dans la conversation d'avant] "))
    # Il répond encore : le bouton attend la fin de sa réponse.
    faux._neuf_fait = False
    await faux._verrou.acquire()
    tache = asyncio.ensure_future(brain.Cerveau.nouvelle_conversation(faux))
    await asyncio.sleep(0.05)
    verifier("cerveau : pendant sa réponse, rien n'est effacé", len(efface), 1)
    faux._verrou.release()
    await asyncio.wait_for(tache, 2)
    verifier("cerveau : après sa réponse, c'est fait", len(efface), 2)

    # _repartir_a_neuf : le /clear, puis le rappel dit d'où vient le fil.
    class Client:
        def __init__(self):
            self.envoye = []

        async def query(self, texte):
            self.envoye.append(texte)

        async def receive_response(self):
            if False:
                yield

    client = Client()
    neuves: list[int] = []
    faux2 = types.SimpleNamespace(_client=client, _journal=journal.append, _totaux=None,
                                  _gardien=types.SimpleNamespace(conversation_neuve=lambda: neuves.append(1)),
                                  _rappel=lambda quand: f"fil {quand}")
    verifier("cerveau : /clear puis le fil « dans la conversation d'avant »",
             (await brain.Cerveau._repartir_a_neuf(faux2, "dans la conversation d'avant"), client.envoye, neuves),
             ("fil dans la conversation d'avant", ["/clear"], [1]))
    verifier("cerveau : après une pause, comme avant", await brain.Cerveau._repartir_a_neuf(faux2), "fil avant une pause")


asyncio.run(cerveau_neuf())


# ---- Steve.app : le tableau de bord dans sa propre app ----
# tableau.ouvrir() la préfère quand elle est installée (open -b), sinon Chrome ou le navigateur comme avant.
lances: list[list[str]] = []
vrai_run, vrai_popen = tableau.subprocess.run, tableau.subprocess.Popen
installee = {"oui": True}
tableau.subprocess.run = lambda cmd, **k: (lances.append(list(cmd)),
                                           types.SimpleNamespace(returncode=0 if installee["oui"] else 1))[1]
tableau.subprocess.Popen = lambda cmd, **k: lances.append(list(cmd))
try:
    app_ecran = tableau.Tableau(etat, {}, journal=dossier / "jervis.log")
    verifier("steve.app : sans tableau en service, rien ne s'ouvre", (app_ecran.ouvrir(), lances), (False, []))
    app_ecran.port = 8799
    verifier("steve.app : installée, le tableau s'ouvre dedans", (app_ecran.ouvrir(), lances),
             (True, [["open", "-b", "local.jervis.steve"]]))
    lances.clear()
    installee["oui"] = False
    app_ecran.ouvrir()
    verifier("steve.app : absente, on retombe sur Chrome ou le navigateur",
             (lances[0], "http://127.0.0.1:8799/" in " ".join(lances[1])), (["open", "-b", "local.jervis.steve"], True))
    lances.clear()
    installee["oui"] = True
    app_ecran.ouvrir("reglages")
    verifier("steve.app : les Réglages gardent leur fenêtre (pas de open -b)",
             (len(lances), "http://127.0.0.1:8799/reglages" in " ".join(lances[0])), (1, True))
finally:
    tableau.subprocess.run, tableau.subprocess.Popen = vrai_run, vrai_popen

# Le code de l'app : elle ne parle qu'à ce Steve-ci et ne garde dedans que le tableau et les Réglages.
racine = Path(__file__).resolve().parent.parent
swift = (racine / "outils" / "steve_app.swift").read_text(encoding="utf-8")
verifier("steve.app : seulement 127.0.0.1, sur son port",
         ('url.host == "127.0.0.1" && url.port == port' in swift, 'URL(string: "http://127.0.0.1:\\(port)/")' in swift),
         (True, True))
verifier("steve.app : dedans, seulement / et /reglages", 'Set<String> = ["/", "/reglages"]' in swift, True)
verifier("steve.app : ni micro ni caméra pour la page", "decisionHandler(.deny)" in swift, True)
verifier("steve.app : la fenêtre fermée, l'app reste", "applicationShouldTerminateAfterLastWindowClosed" in swift, True)
construire = (racine / "outils" / "construire_steve.sh").read_text(encoding="utf-8")
verifier("steve.app : ne remplace jamais une app qui n'est pas la sienne",
         ('ID="local.jervis.steve"' in construire, "n'est pas la nôtre : je n'y touche pas" in construire,
          "rm -rf" in construire), (True, True, False))
installe = (racine / "installer.command").read_text(encoding="utf-8")
verifier("steve.app : installer.command la fabrique", "outils/construire_steve.sh" in installe, True)

print(f"\n{'✅' if not echecs else '❌'} ton Mac : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
