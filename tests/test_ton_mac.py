"""« Ton Mac » et « ＋ Nouveau » : rester éveillé, éteindre l'écran, couper le son (eveil.py), et une conversation
neuve qui garde sa mémoire et le fil de la précédente (brain, chat, tableau).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_ton_mac.py

Rien ne touche au vrai Mac : caffeinate, ps, pmset et osascript sont remplacés par des faux, eveil.json est écrit
dans un dossier temporaire.
"""

import asyncio
import os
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
mac = {"muet": False, "osascript": True}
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
    if commande[0] == "osascript":
        if not mac["osascript"]:
            return ""
        script = commande[2]
        if script.startswith("set volume output muted"):
            mac["muet"] = script.endswith("true")
            return ""
        return "true\n" if mac["muet"] else "false\n"
    return ""


def faux_tuer(pid: int) -> None:
    tues.append(pid)
    vivants.pop(pid, None)


eveil.LANCER, eveil.SORTIE, eveil.TUER = faux_lancer, fausse_sortie, faux_tuer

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
for nom in ("nouveau-chat", "eveil", "ecran", "son"):
    verifier(f"tableau : le bouton « {nom} » existe", callable(ecran.action(nom)), True)
    verifier(f"tableau : « {nom} » marche depuis ton téléphone", nom in tableau.ACTIONS_DISTANTES, True)
for nom in ("memoire", "journal", "carnet", "reglages"):
    verifier(f"tableau : « {nom} » reste réservé au Mac", nom in tableau.ACTIONS_DISTANTES, False)
eveil._ecrire({"voulu": False})
verifier("tableau : « mac » dans ce que la page reçoit", ecran.instantane()["mac"],
         {"eveil": {"eveille": False, "depuis": None, "jusqu_a": None}, "son_coupe": True})
ecran.action("eveil")()
verifier("tableau : le bouton l'allume, la page le voit tout de suite", ecran.instantane()["mac"]["eveil"]["eveille"], True)
ecran.action("son")()
verifier("tableau : le bouton son", (mac["muet"], ecran.instantane()["mac"]["son_coupe"]), (False, False))
ecran.action("eveil")()
verifier("tableau : rééteint", ecran.instantane()["mac"]["eveil"]["eveille"], False)
verifier("tableau : « nouveau-chat » quand il n'écoute pas encore → rien", ecran.action("nouveau-chat")(), False)

page = tableau.PAGE.read_text(encoding="utf-8")
for morceau in ('data-mac="eveil"', 'data-mac="ecran"', 'data-mac="son"', 'id="s-eveil"', 'id="s-ecran"', 'id="s-son"',
                'id="b-nouveau"', 'id="b-nouveau-salon"', '"/action/nouveau-chat"', "peindreMac(e);", 'id="message"'):
    verifier(f"page : {morceau}", morceau in page, True)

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

print(f"\n{'✅' if not echecs else '❌'} ton Mac : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
