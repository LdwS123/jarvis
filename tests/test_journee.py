"""« Ma journée » sur le tableau de bord : rappels, rendez-vous, batterie, météo, lus en parallèle et gardés un
moment (journee.py), les routes /journee et /journee/ville (tableau.py) et le panneau de la page.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_journee.py

Rien ne touche au vrai Mac ni au web : osascript, pmset et Open-Meteo sont remplacés par des faux, journee.json et
reunions_a_venir.json sont écrits dans un dossier temporaire.
"""

import http.client
import json
import os
import socket
import tempfile
import threading
import time
import types
from datetime import datetime
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

os.environ.setdefault("JERVIS_REGLAGES", "non")
from jervis import eveil, journee, outils, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


dossier = Path(tempfile.mkdtemp(prefix="jervis-journee-"))
journee.FICHIER = dossier / "journee.json"
journee.REUNIONS = dossier / "reunions_a_venir.json"
eveil.FICHIER = dossier / "eveil.json"
outils.MEMOIRE, outils.JOURNAL = dossier / "memoire.md", dossier / "journal.jsonl"

# --- Les faux : un Mac et un Open-Meteo qui répondent ce qu'on veut -------------------------------------
mac = {"rappels": "FIN", "batt": "Now drawing from 'Battery Power'\n -InternalBattery-0 (id=1)\t64%; discharging; 3:10 remaining present: true\n",
       "lent": 0.0, "appels": 0}


def fausse_sortie(*commande: str, delai: float = 12) -> str:
    if commande[0] == "osascript":
        mac["appels"] += 1
        time.sleep(mac["lent"])
        return mac["rappels"]
    if commande[0] == "pmset":
        return mac["batt"]
    return ""


web = {"villes": {"Lyon": {"name": "Lyon", "latitude": 45.75, "longitude": 4.85}}, "demandes": []}


def faux_web(url: str, params: dict) -> dict:
    web["demandes"].append((url, dict(params)))
    if url == journee.GEOCODAGE:
        t = web["villes"].get(params["name"])
        return {"results": [t]} if t else {}
    return {"current": {"time": "2026-11-30T09:00", "temperature_2m": 7.6, "apparent_temperature": 5.2, "weather_code": 3,
                        "wind_speed_10m": 14.4, "is_day": 1},
            "hourly": {"time": [f"2026-11-30T{h:02d}:00" for h in range(24)], "temperature_2m": [float(h) for h in range(24)],
                       "weather_code": [61] * 24, "precipitation_probability": [40] * 24},
            "daily": {"temperature_2m_min": [2.4], "temperature_2m_max": [9.5], "precipitation_probability_max": [70],
                      "sunrise": ["2026-11-30T08:12"], "sunset": ["2026-11-30T16:58"]}}


journee.SORTIE, journee.TELECHARGER = fausse_sortie, faux_web
eveil.SORTIE = lambda *c, **k: ""

# --- Les rappels : triés, l'état de chacun ------------------------------------------------------------------
midi = datetime(2026, 11, 30, 12, 0)
lu = journee.lire_rappels("2026-11-30-15-30\tAppeler le garage\n-\tAcheter du pain\n2026-11-29-9-0\tPayer   la facture\n"
                          "2026-12-1-10-0\tDentiste\n2026-12-9-8-0\tPlus tard\n2026-11-30-9-5\tCourrier\n\t\n", midi)
verifier("rappels : triés (retard, aujourd'hui, sans date, bientôt), plus tard laissé",
         [(r["titre"], r["etat"]) for r in lu["rappels"]],
         [("Payer la facture", "retard"), ("Courrier", "retard"), ("Appeler le garage", "aujourdhui"),
          ("Acheter du pain", "libre"), ("Dentiste", "bientot")])
verifier("rappels : le total ne compte pas « plus tard »", lu["total"], 5)
verifier("rappels : l'heure au format de la page", lu["rappels"][2]["quand"], "2026-11-30 15:30")
verifier("rappels : sans date → quand None", lu["rappels"][3]["quand"], None)
verifier("rappels : date impossible → sans date", journee.lire_rappels("2026-2-31-9-0\tBizarre\n", midi)["rappels"][0]["etat"], "libre")
verifier("rappels : au plus RAPPELS_MAX", len(journee.lire_rappels("".join(f"-\tr{i}\n" for i in range(30)), midi)["rappels"]),
         journee.RAPPELS_MAX)
mac["rappels"] = "-\tLait\nFIN"
verifier("rappels : la réponse de Rappels", journee.rappels()["rappels"], [{"titre": "Lait", "etat": "libre", "quand": None}])
mac["rappels"] = ""
verifier("rappels : Rappels muet (pas autorisé) → None, pas « aucun rappel »", journee.rappels(), None)
mac["rappels"] = "FIN"
verifier("rappels : aucun → total 0", {k: v for k, v in journee.rappels().items() if k != "lu"}, {"rappels": [], "total": 0})
# Rappels est fermé : il ne l'ouvre que si tu l'as demandé (le survol du bouton le lançait à chaque fois).
_demandes, _avant = [], journee.SORTIE
journee.SORTIE = lambda *c, **k: ("" if "Reminders" not in c[-1] else (_demandes.append(c[-1]), "FERME" if "not true" not in c[-1] else "-\tLait\nFIN")[1])
journee.oublier()
verifier("rappels : app fermée → pas ouverte, et il le dit", journee.rappels(), {"rappels": [], "total": 0, "ferme": True})
d = journee.journee()
verifier("journée : ouvrir la page n'ouvre pas Rappels", (d["rappels"]["ferme"], "not false" in _demandes[-1]), (True, True))
d = journee.journee(frais=True)
verifier("journée : Actualiser l'ouvre et lit", (d["rappels"]["total"], "ferme" in d["rappels"], "not true" in _demandes[-1]), (1, False, True))
r = journee.rappels()
verifier("rappels : refermée ensuite → ceux lus aujourd'hui restent", (r["total"], r["ferme"], bool(r["lu"])), (1, True, True))
journee._caches["rappels"][1]["lu"] = "2020-01-01 09:00"
verifier("rappels : ceux d'un autre jour ne restent pas", journee.rappels(), {"rappels": [], "total": 0, "ferme": True})
verifier("rappels : toujours refermé, même lu trop tard",
         journee._SCRIPT_RAPPELS.index("end try") < journee._SCRIPT_RAPPELS.index("to quit") < journee._SCRIPT_RAPPELS.index("if not lu"), True)
journee.SORTIE = _avant
journee.oublier()

# --- La batterie -----------------------------------------------------------------------------------------------
verifier("batterie : sur batterie", journee.lire_batterie(mac["batt"]), {"pourcent": 64, "secteur": False, "charge": False})
verifier("batterie : sur secteur, en charge",
         journee.lire_batterie("Now drawing from 'AC Power'\n -InternalBattery-0 (id=1)\t81%; charging; 0:40 remaining\n"),
         {"pourcent": 81, "secteur": True, "charge": True})
verifier("batterie : Mac de bureau → None", journee.lire_batterie("Now drawing from 'AC Power'\n"), None)

# --- Les rendez-vous de l'heure qui vient --------------------------------------------------------------------
verifier("rendez-vous : pas de fichier → liste vide", journee.reunions(midi)["evenements"], [])
journee.REUNIONS.write_text(json.dumps({"releve": "2026-11-30 11:55", "evenements": [
    {"debut": "2026-11-30 12:30", "titre": "Point   équipe", "participants": ["a@x", "b@x", " "]},
    {"debut": "2026-11-30 10:00", "titre": "Trop tôt"},
    {"debut": "2026-12-01 09:00", "titre": "Demain"},
    {"debut": "pas une date", "titre": "Abîmé"},
    {"debut": "2026-11-30 11:30", "titre": "En cours"}, "n'importe quoi"]}), encoding="utf-8")
r = journee.reunions(midi)
verifier("rendez-vous : aujourd'hui, depuis une heure, triés",
         [(e["debut"], e["titre"], e["avec"]) for e in r["evenements"]],
         [("2026-11-30 11:30", "En cours", 0), ("2026-11-30 12:30", "Point équipe", 2)])
verifier("rendez-vous : l'heure du relevé", r["releve"], "2026-11-30 11:55")
journee.REUNIONS.write_text("abîmé", encoding="utf-8")
verifier("rendez-vous : fichier abîmé → liste vide", journee.reunions(midi)["evenements"], [])

# --- La météo -----------------------------------------------------------------------------------------------------
verifier("météo : sans ville → on la demande, rien ne part", (journee.meteo(), web["demandes"]), ({"sans_ville": True}, []))
verifier("ville : introuvable → None, rien d'écrit", (journee.choisir_ville("Atlantide"), journee.FICHIER.exists()), (None, False))
verifier("ville : trouvée et retenue", journee.choisir_ville("  Lyon "), {"ville": "Lyon", "nom": "Lyon", "lat": 45.75, "lon": 4.85})
verifier("ville : seul son nom part au géocodage", web["demandes"][-1][1]["name"], "Lyon")
w = journee.meteo()
verifier("météo : l'essentiel", {k: w[k] for k in ("lieu", "t", "ressenti", "code", "vent", "jour", "min", "max", "pluie", "lever", "coucher")},
         {"lieu": "Lyon", "t": 8, "ressenti": 5, "code": 3, "vent": 14, "jour": True, "min": 2, "max": 10, "pluie": 70,
          "lever": "08:12", "coucher": "16:58"})
verifier("météo : les 12 heures qui viennent, à partir de maintenant", [h["h"] for h in w["heures"]], list(range(9, 21)))
verifier("météo : chaque heure", w["heures"][0], {"h": 9, "t": 9, "code": 61, "pluie": 40})
verifier("météo : seules les coordonnées partent", sorted(k for k in web["demandes"][-1][1] if k in ("latitude", "longitude", "name")),
         ["latitude", "longitude"])
journee.TELECHARGER = lambda *a: (_ for _ in ()).throw(OSError("hors ligne"))
verifier("météo : hors ligne → None", journee.meteo(), None)
verifier("ville : hors ligne → None", journee.choisir_ville("Paris"), None)
journee.TELECHARGER = faux_web
verifier("ville : un nom vide l'oublie", (journee.choisir_ville(""), journee.FICHIER.exists(), journee.meteo()),
         ({}, False, {"sans_ville": True}))
journee.FICHIER.write_text('{"lat": "pas un nombre", "lon": 3}', encoding="utf-8")
verifier("ville : fichier abîmé → sans ville", journee.ville(), {})
journee.choisir_ville("Lyon")

# --- Tout ensemble : en parallèle, gardé, et ce qui traîne arrive au passage suivant --------------------------
journee.oublier()
mac["rappels"], mac["appels"] = "-\tLait\nFIN", 0
d = journee.journee()
verifier("journée : tout est là", (d["attente"], d["rappels"]["total"], d["meteo"]["lieu"], d["mac"]["batterie"]["pourcent"], "evenements" in d["reunions"]),
         ([], 1, "Lyon", 64, True))
journee.journee()
verifier("journée : les rappels gardés une minute (Rappels pas relu)", mac["appels"], 1)
journee.journee(frais=True)
verifier("journée : « Actualiser » relit tout", mac["appels"], 2)
journee.oublier()
mac["lent"], mac["rappels"] = 1.0, "-\tPain\nFIN"
debut = time.monotonic()
d = journee.journee(attente_s=0.2)
verifier("journée : Rappels lent → la page n'attend pas", (time.monotonic() - debut < 0.9, d["attente"], d["rappels"]),
         (True, ["rappels"], None))
verifier("journée : le reste est déjà là", d["meteo"]["lieu"], "Lyon")
d2 = journee.journee(attente_s=0.2)
verifier("journée : pas deux lectures de Rappels en même temps", mac["appels"], 3)
time.sleep(1.0)
d = journee.journee(attente_s=0.2)
verifier("journée : au passage suivant, les rappels sont arrivés", (d["attente"], d["rappels"]["rappels"][0]["titre"]), ([], "Pain"))
mac["lent"] = 0.0
mac["rappels"] = ""
d = journee.journee(frais=True)
verifier("journée : Rappels muet ensuite → l'ancien reste affiché", d["rappels"]["rappels"][0]["titre"], "Pain")
mac["rappels"] = "FIN"

# --- La page ------------------------------------------------------------------------------------------------------
page = tableau.PAGE.read_text(encoding="utf-8")
for morceau in ('id="journee"', 'data-journee', 'id="j-anneau"', 'id="j-meteo"', 'id="j-rdv"', 'id="j-rappels"', 'id="j-mac"',
                'id="j-point"', 'id="j-actualiser"', '"/journee/ville"', "function chargerJournee", "fermerJournee(); return;",
                "prefers-reduced-motion"):
    verifier(f"page : {morceau}", morceau in page, True)
verifier("page : « Ma journée » ne part plus à Claude d'un coup", "Fais-moi le point de ma journée : mon agenda, mes mails importants et mes rappels." in page, False)
verifier("page : jamais innerHTML dans le panneau", "innerHTML" in page[page.index("// --- Ma journée"):], False)

# --- Le serveur : seulement avec le jeton ----------------------------------------------------------------------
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
    def demander(methode: str, chemin: str, corps: bytes | None = None, **entetes: str):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        c.request(methode, chemin, body=corps, headers={"Host": f"127.0.0.1:{port}", **entetes})
        r = c.getresponse()
        lu = r.read()
        c.close()
        return r, lu

    jeton = {"X-Jeton": ecran.jeton}
    verifier("serveur : /journee sans jeton → refusé", demander("GET", "/journee")[0].status, 403)
    verifier("serveur : /journee d'un autre site → refusé", demander("GET", "/journee", Host="mechant.example", **jeton)[0].status, 403)
    r, lu = demander("GET", "/journee", **jeton)
    d = json.loads(lu) if r.status == 200 else {}
    verifier("serveur : /journee avec le jeton", (r.status, sorted(d)),
             (200, ["attente", "echanges", "mac", "meteo", "rappels", "reunions"]))
    verifier("serveur : /journee/ville sans jeton → refusé",
             demander("POST", "/journee/ville", json.dumps({"ville": "Lyon"}).encode())[0].status, 403)
    verifier("serveur : ville introuvable → 404",
             demander("POST", "/journee/ville", json.dumps({"ville": "Atlantide"}).encode(), **jeton)[0].status, 404)
    r, lu = demander("POST", "/journee/ville", json.dumps({"ville": "Lyon"}).encode(), **jeton)
    verifier("serveur : ville trouvée", (r.status, json.loads(lu)), (200, {"nom": "Lyon"}))
    ecran.arreter()

print(f"\n{'✅' if not echecs else '❌'} ma journée : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
