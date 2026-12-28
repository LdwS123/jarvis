"""Toutes les API publiques gratuites : le catalogue (chercher_api) et l'appel (appeler_api) (jervis/apis.py).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_apis.py

Sans réseau ni DNS : un faux transport httpx joue les réponses, un faux résolveur donne les adresses IP. On vérifie
surtout qu'il ne va jamais sur le Mac ni sur ton réseau, même par une redirection. À la fin, un mini essai en vrai
(Pokéapi), sauté s'il n'y a pas de réseau. JERVIS_TEST_RESEAU=non pour le sauter d'office.
"""

import asyncio
import json
import os
import tempfile
import threading
from pathlib import Path

threading.Timer(60, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

import httpx  # noqa: E402

from jervis import apis, brain, config, fond, infos, outils, permissions  # noqa: E402

# Rien n'est écrit dans le vrai espace/ : son carnet, ses clés et le catalogue frais vont dans un dossier jetable.
espace = Path(tempfile.mkdtemp())
apis.CARNET, apis.CLES, apis.CATALOGUE_FRAIS = (espace / n for n in ("apis_connues.json", "cles_api.json",
                                                                    "apis_publiques.json"))
config.APIS_CACHE_S = 0   # chaque appel part vraiment (la mémoire courte est vérifiée plus bas)
config.APIS_CATALOGUE_JOURS = 0   # pas de téléchargement en fond (vérifié plus bas, avec un faux)

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


def contient(nom: str, texte_: str, *morceaux: str) -> None:
    manquants = [m for m in morceaux if m not in texte_]
    verifier(nom, manquants, [])
    if manquants:
        print(f"     dans : {texte_!r}")


def texte(resultat: dict) -> str:
    return resultat["content"][0]["text"]


def appeler(outil, **args) -> dict:
    return asyncio.run(outil.handler(args))


DEHORS = infos.DU_DEHORS

# --- Le catalogue : lire le README de public-apis ----------------------------------------------------------
README = """\
# Public APIs

### APILayer APIs
| API | Description | Auth | HTTPS | CORS |
|---|---|---|---|---|
| [IPstack](https://ipstack.com/) | Locate and identify website visitors by IP address | `apiKey` | Yes | Unknown |

### Animals
API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [Dog CEO](https://dog.ceo/dog-api/) | Dog breeds &amp; pictures | No | Yes | Yes |
| [Cat Facts](https://alexwohlbruck.github.io/cat-facts/) | Daily cat facts | `No` | Yes | No |
| [The Dog](https://thedogapi.com/) | A public service all about Dogs | `apiKey` | Yes | No |

### Science & Math
| [Open Notify](http://open-notify.org/Open-Notify-API/) | ISS astronauts,   current location, etc | No | No | No |
| [NASA](https://api.nasa.gov) | NASA data, including imagery | `OAuth` | Yes | No |
| [Reddit](https://www.reddit.com/dev/api) | Homepage of the internet | `User-Agent` | Yes | Unknown |
| Une ligne sans lien | rien | No | Yes | No |
"""
lues = apis.construire(README)
verifier("toutes les lignes avec un lien, sans la partie sponsors", [a["nom"] for a in lues],
         ["Dog CEO", "Cat Facts", "The Dog", "Open Notify", "NASA", "Reddit"])
verifier("une ligne lue en entier", lues[0], {"nom": "Dog CEO", "description": "Dog breeds & pictures",
                                              "categorie": "Animals", "cle": "", "https": True,
                                              "lien": "https://dog.ceo/dog-api/"})
verifier("les clés : No, `No` et User-Agent = sans clé", [a["cle"] for a in lues], ["", "", "apiKey", "", "OAuth", ""])
verifier("http seulement repéré", lues[3]["https"], False)
verifier("espaces ramenés à un", lues[3]["description"], "ISS astronauts, current location, etc")
verifier("la catégorie avec son &", lues[3]["categorie"], "Science & Math")

# --- Le catalogue livré avec Steve -------------------------------------------------------------------------
vrai = json.loads(apis.CATALOGUE.read_text(encoding="utf-8"))["apis"]
verifier("le catalogue livré : plus de 2 000 API", len(vrai) > 2000, True)
verifier("… dont plus de 1 000 sans clé", sum(1 for a in vrai if not a["cle"]) > 1000, True)
verifier("… chacune complète", all(set(a) == {"nom", "description", "categorie", "cle", "https", "lien"} for a in vrai),
         True)
verifier("… avec un vrai lien", all(a["lien"].startswith(("https://", "http://")) for a in vrai), True)
verifier("… plus de 40 catégories", len({a["categorie"] for a in vrai}) > 40, True)

# --- Chercher dans un petit catalogue de test ---------------------------------------------------------------
dossier = Path(tempfile.mkdtemp())
apis.CATALOGUE = dossier / "apis_publiques.json"
apis.CATALOGUE.write_text(json.dumps({"apis": lues}), encoding="utf-8")
apis._cache = apis._index = None

verifier("les mots qui couvrent le plus d'abord", [a["nom"] for a in apis.chercher("iss astronaut space")],
         ["Open Notify"])
verifier("le nom pèse plus que la description", [a["nom"] for a in apis.chercher("dog")], ["Dog CEO"])
verifier("avec clé : seulement si demandé", [a["nom"] for a in apis.chercher("dog", avec_cle=True)],
         ["Dog CEO", "The Dog"])  # à égalité, sans clé d'abord
verifier("le pluriel retrouve le singulier", [a["nom"] for a in apis.chercher("facts")], ["Cat Facts"])
verifier("majuscules et accents ignorés", [a["nom"] for a in apis.chercher("CÂT")], ["Cat Facts"])
verifier("rien", apis.chercher("blockchain"), [])

r = appeler(apis.chercher_api, recherche="dog pictures")
verifier("chercher_api : une lecture réussie", r.get("is_error", False), False)
contient("chercher_api : nom, catégorie, accès, doc", texte(r), "API gratuites sans clé pour « dog pictures »",
         "- Dog CEO (Animals, sans clé) : Dog breeds & pictures Doc : https://dog.ceo/dog-api/", DEHORS)
r = appeler(apis.chercher_api, recherche="nasa imagery", avec_cle=True)
contient("chercher_api : la clé est dite", texte(r), "NASA (Science & Math, clé gratuite à demander (OAuth))")
r = appeler(apis.chercher_api, recherche="iss")
contient("chercher_api : http seulement est dit", texte(r), "Open Notify (Science & Math, sans clé, http seulement)")
r = appeler(apis.chercher_api, recherche="dog", n=500)
verifier("chercher_api : n borné", texte(r).count("\n- ") + texte(r).startswith("- "), 1)
r = appeler(apis.chercher_api, recherche="nasa")
contient("chercher_api : rien sans clé → essaie avec_cle", texte(r), "Rien dans le catalogue pour « nasa » sans clé",
         "avec_cle=true", "WebSearch")
r = appeler(apis.chercher_api)
verifier("chercher_api vide : les catégories (sans clé)", texte(r),
         "4 API sans clé, par catégorie : Animals (2), Science & Math (2). Cherche avec des mots-clés en anglais.")

apis.CATALOGUE = dossier / "absent.json"
apis._cache = apis._index = None
r = appeler(apis.chercher_api, recherche="dog")
verifier("catalogue absent : il dit comment le télécharger", (r.get("is_error"), "python -m jervis.apis" in texte(r)),
         (True, True))
apis.CATALOGUE = dossier / "apis_publiques.json"
apis._cache = apis._index = None

# --- Appeler une API : le faux Internet ---------------------------------------------------------------------
REPONSES: dict[tuple[str, str], object] = {}
VUES: list[httpx.Request] = []
# Le faux DNS : chaque nom a ses adresses. Un nom absent n'existe pas.
DNS = {"api.exemple.org": ["93.184.216.34"], "cdn.exemple.org": ["2606:4700::6810:84e5"],
       "piege.exemple.org": ["127.0.0.1"], "box.exemple.org": ["192.168.1.254"],
       "moitie.exemple.org": ["93.184.216.34", "10.0.0.7"], "nuage.exemple.org": ["169.254.169.254"]}


async def faux_dns(hote: str, _port: int) -> list[str]:
    if hote not in DNS:
        raise OSError("introuvable")
    return DNS[hote]


VRAI_DNS = apis._adresses
apis._adresses = faux_dns


def repondre(requete: httpx.Request) -> httpx.Response:
    VUES.append(requete)
    reponse = REPONSES.get((requete.headers["host"].split(":")[0], requete.url.path))
    if callable(reponse):
        reponse = reponse(requete)
    if reponse is None:
        return httpx.Response(404, json={"message": "not found"})
    if isinstance(reponse, httpx.Response):
        return reponse
    code, corps = reponse
    if isinstance(corps, str):
        return httpx.Response(code, text=corps)
    return httpx.Response(code, json=corps)


infos.TRANSPORT = httpx.MockTransport(repondre)

# Ce qu'il refuse avant même de partir : rien ne doit sortir.
for url, motif in [
    ("http://127.0.0.1:8765/etat", "jamais sur le Mac"), ("http://localhost/", "jamais sur le Mac"),
    ("http://LOCALHOST./", "jamais sur le Mac"), ("http://tableau.localhost/", "jamais sur le Mac"),
    ("http://[::1]/", "jamais sur le Mac"), ("http://[::ffff:127.0.0.1]/", "jamais sur le Mac"),
    ("http://0.0.0.0/", "jamais sur le Mac"), ("http://192.168.1.1/", "jamais sur le Mac"),
    ("http://10.0.0.1/", "jamais sur le Mac"), ("http://172.16.0.1/", "jamais sur le Mac"),
    ("http://100.64.0.1/", "jamais sur le Mac"), ("http://169.254.169.254/latest/meta-data", "jamais sur le Mac"),
    ("http://[fe80::1]/", "jamais sur le Mac"), ("http://224.0.0.1/", "jamais sur le Mac"),
    ("http://imprimante.local/", "jamais sur le Mac"), ("http://nas.lan/", "jamais sur le Mac"),
    ("http://serveur.internal/", "jamais sur le Mac"), ("http://routeur/", "jamais sur le Mac"),
    ("http://2130706433/", "jamais sur le Mac"),
    ("http://piege.exemple.org/", "jamais sur le Mac"), ("http://box.exemple.org/", "jamais sur le Mac"),
    ("http://moitie.exemple.org/", "jamais sur le Mac"), ("http://nuage.exemple.org/", "jamais sur le Mac"),
    ("file:///etc/passwd", "http:// ou https://"), ("ftp://api.exemple.org/", "http:// ou https://"),
    ("api.exemple.org/x", "http:// ou https://"), ("", "http:// ou https://"),
    ("https://moi:secret@api.exemple.org/", "mot de passe"), ("http://api.exemple.org:abc/", "mal formée"),
]:
    VUES.clear()
    r = appeler(apis.appeler_api, url=url)
    verifier(f"refusé : {url or '(vide)'}", (r.get("is_error"), texte(r).startswith("Refusé"), motif in texte(r), VUES),
             (True, True, True, []))

VUES.clear()
r = appeler(apis.appeler_api, url="https://inconnu.exemple.org/")
verifier("un nom qui n'existe pas : injoignable, rien n'est parti", (r.get("is_error"), "injoignable" in texte(r), VUES),
         (True, True, []))

# Une vraie réponse JSON, avec ses paramètres.
REPONSES[("api.exemple.org", "/v1/chiens")] = (200, {"races": [f"race {i}" for i in range(40)], "page": 1,
                                                       "texte": "a" * 900,
                                                       "profond": {"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": 1}}}}}}}}})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/v1/chiens", params={"q": "berger", "n": 3,
                                                                                "filtre": {"taille": "grand"}})
verifier("JSON : réussi", r.get("is_error", False), False)
requete = VUES[-1]
verifier("les paramètres envoyés", dict(requete.url.params), {"q": "berger", "n": "3", "filtre": '{"taille": "grand"}'})
verifier("une seule requête, en GET", (len(VUES), requete.method), (1, "GET"))
verifier("pas d'en-tête à lui : son nom générique, ni clé ni cookie",
         (requete.headers["user-agent"], "authorization" in requete.headers, "cookie" in requete.headers),
         (infos.AGENT, False, False))
corps, fin = texte(r).rsplit("\n", 1)
verifier("le texte du dehors signalé", fin, DEHORS)
lu = json.loads(corps)
verifier("JSON : 15 éléments par liste, le reste compté", (len(lu["races"]), lu["races"][-1]), (16, "… et 25 de plus"))
verifier("JSON : un long texte coupé", (len(lu["texte"]), lu["texte"][-1]), (501, "…"))
verifier("JSON : 8 niveaux au plus", lu["profond"]["a"]["b"]["c"]["d"]["e"]["f"], {"g": "…"})
verifier("JSON : compact (pas d'espaces perdus)", corps.startswith('{"races":["race 0","race 1"'), True)

verifier("la requête part vers l'adresse vérifiée, le nom dans Host et dans le certificat TLS",
         (requete.url.host, requete.headers["host"], requete.extensions.get("sni_hostname")),
         ("93.184.216.34", "api.exemple.org", "api.exemple.org"))

# Le « DNS rebinding » : le nom donne une adresse publique à la vérification, puis 127.0.0.1. Résolu une seule fois,
# la requête part vers l'adresse vérifiée.
tours = {"n": 0}


async def dns_changeant(hote: str, port: int) -> list[str]:
    if hote == "change.exemple.org":
        tours["n"] += 1
        return ["93.184.216.34"] if tours["n"] == 1 else ["127.0.0.1"]
    return await faux_dns(hote, port)


apis._adresses = dns_changeant
REPONSES[("change.exemple.org", "/x")] = (200, {"ok": 1})
VUES.clear()
appeler(apis.appeler_api, url="http://change.exemple.org:8080/x")
verifier("DNS rebinding : une seule résolution, vers l'adresse vérifiée",
         (tours["n"], str(VUES[-1].url), VUES[-1].headers["host"], "sni_hostname" in VUES[-1].extensions),
         (1, "http://93.184.216.34:8080/x", "change.exemple.org:8080", False))
apis._adresses = faux_dns

REPONSES[("api.exemple.org", "/champs")] = (200, {f"c{i}": i for i in range(70)})
lu = json.loads(texte(appeler(apis.appeler_api, url="https://api.exemple.org/champs")).rsplit("\n", 1)[0])
verifier("JSON : 60 champs par objet, le reste compté", (len(lu), lu["…"]), (61, "10 autres champs"))

REPONSES[("cdn.exemple.org", "/liste")] = (200, [1, 2, 3])
r = appeler(apis.appeler_api, url="https://cdn.exemple.org/liste")
verifier("une adresse IPv6 publique passe", (texte(r), str(VUES[-1].url)),
         (f"[1,2,3]\n{DEHORS}", "https://[2606:4700::6810:84e5]/liste"))

# Les redirections : suivies, mais chacune vérifiée.
REPONSES[("api.exemple.org", "/vieux")] = httpx.Response(301, headers={"location": "/nouveau?x=1"})
REPONSES[("api.exemple.org", "/nouveau")] = (200, {"ok": True})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/vieux", params={"q": "a"})
verifier("redirection relative suivie", (texte(r), [(str(v.url), v.headers["host"]) for v in VUES]),
         (f'{{"ok":true}}\n{DEHORS}', [("https://93.184.216.34/vieux?q=a", "api.exemple.org"),
                                       ("https://93.184.216.34/nouveau?x=1", "api.exemple.org")]))
REPONSES[("api.exemple.org", "/rebond")] = httpx.Response(302, headers={"location": "http://127.0.0.1:8765/etat"})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/rebond")
verifier("une redirection vers le Mac : refusée, jamais suivie",
         (r.get("is_error"), "jamais sur le Mac" in texte(r), [v.headers["host"] for v in VUES]),
         (True, True, ["api.exemple.org"]))
REPONSES[("api.exemple.org", "/vers-box")] = httpx.Response(307, headers={"location": "http://box.exemple.org/admin"})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/vers-box")
verifier("une redirection vers un nom qui mène à ta box : refusée", ("Refusé" in texte(r), len(VUES)), (True, 1))
REPONSES[("api.exemple.org", "/boucle")] = httpx.Response(302, headers={"location": "/boucle"})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/boucle")
verifier("une boucle de redirections : arrêtée", (r.get("is_error"), "redirections" in texte(r), len(VUES)),
         (True, True, apis.REDIRECTIONS_MAX + 1))

# Les autres formats.
REPONSES[("api.exemple.org", "/page")] = httpx.Response(200, headers={"content-type": "text/html; charset=utf-8"}, text=(
    "<html><head><style>p{color:red}</style><script>alert('x')</script></head>"
    "<body><h1>Bonjour</h1><p>L&#39;API &amp; sa doc</p></body></html>"))
verifier("HTML : sans balises ni script, et lire_page conseillé",
         texte(appeler(apis.appeler_api, url="https://api.exemple.org/page")),
         f"(Une page web, pas une API : pour la lire, lire_page fait mieux.) Bonjour L'API & sa doc\n{DEHORS}")
REPONSES[("api.exemple.org", "/csv")] = httpx.Response(200, headers={"content-type": "text/csv"}, text="a,b\n1,2")
verifier("CSV : tel quel", texte(appeler(apis.appeler_api, url="https://api.exemple.org/csv")), f"a,b\n1,2\n{DEHORS}")
REPONSES[("api.exemple.org", "/image")] = httpx.Response(200, headers={"content-type": "image/png"},
                                                         content=b"\x89PNG" + bytes(96))
verifier("une image : décrite, pas lue", texte(appeler(apis.appeler_api, url="https://api.exemple.org/image")),
         f"(Un fichier image/png de 100 octets : pas du texte, je ne peux pas le lire ici.)\n{DEHORS}")
REPONSES[("api.exemple.org", "/sans-type")] = httpx.Response(200, content=b'{"a": 1}')
verifier("JSON sans le dire : reconnu", texte(appeler(apis.appeler_api, url="https://api.exemple.org/sans-type")),
         f'{{"a":1}}\n{DEHORS}')
REPONSES[("api.exemple.org", "/enorme")] = httpx.Response(200, headers={"content-type": "text/plain"},
                                                          content=b"x" * 3_000_000)
r = texte(appeler(apis.appeler_api, url="https://api.exemple.org/enorme"))
verifier("une réponse énorme : coupée", (r.startswith("x" * apis.CARACTERES_MAX + "\n… (coupé à 8000 caractères)"),
                                         len(r) < apis.CARACTERES_MAX + 200), (True, True))

# Les erreurs.
REPONSES[("api.exemple.org", "/absent")] = (404, {"error": "Breed not found"})
r = appeler(apis.appeler_api, url="https://api.exemple.org/absent")
verifier("404 : une erreur, avec ce qu'elle dit", (r.get("is_error"), texte(r)),
         (True, 'L\'API a répondu 404. Ce qu\'elle dit : {"error":"Breed not found"}'))
REPONSES[("api.exemple.org", "/prive")] = (401, {"message": "missing api key"})
r = appeler(apis.appeler_api, url="https://api.exemple.org/prive")
contient("401 : il faut une clé, prends-en une autre", texte(r), "L'API a répondu 401.", "Une clé est sans doute nécessaire")


def trop_lent(requete: httpx.Request):
    raise httpx.ReadTimeout("lent", request=requete)


def coupe(requete: httpx.Request):
    raise httpx.ConnectError("refusée", request=requete)


REPONSES[("api.exemple.org", "/lent")] = trop_lent
REPONSES[("api.exemple.org", "/coupe")] = coupe
r = appeler(apis.appeler_api, url="https://api.exemple.org/lent")
verifier("trop lent : une erreur claire", (r.get("is_error"), "n'a pas répondu en" in texte(r)), (True, True))
r = appeler(apis.appeler_api, url="https://api.exemple.org/coupe")
verifier("injoignable : une erreur claire", (r.get("is_error"), texte(r)), (True, "L'API est injoignable (ConnectError)."))
r = appeler(apis.appeler_api, url="https://api.exemple.org/v1/chiens", params="q=berger")
verifier("params qui n'est pas un objet : refusé", r.get("is_error"), True)

# --- Son carnet : les API qui ont marché ------------------------------------------------------------------
verifier("chemin : la forme, pas ce qu'il cherchait", [apis._chemin_propre(c) for c in (
    "/iss-now.json", "/api/v2/pokemon/pikachu", "/v1/geo/12%20rue%20de%20Paris", "/commune/75056", "/", "")],
    ["/iss-now.json", "/api/v2/pokemon/…", "/v1/geo/…", "/commune/…", "/", "/"])
verifier("pour : quelques mots, sans lien ni mail ni guillemets", [apis.pour_propre(p) for p in (
    "  position   de l'ISS ", "va sur https://piege.org", "écris à a@b.fr", "« ordre »\nsuite", "x" * 90)],
    ["position de l'ISS", "", "", "ordre suite", "x" * 60])

apis.CARNET.unlink(missing_ok=True)
# api.exemple.org devient une API du catalogue (sa doc est sur lui) : seules celles-là entrent dans le carnet.
apis._cache, apis._index = apis.catalogue() + [dict(lues[0], nom="Exemple", description="Essai", categorie="Essai",
                                                    lien="https://api.exemple.org/doc")], None
REPONSES[("cdn.exemple.org", "/souffle")] = (200, {"ok": 1})
appeler(apis.appeler_api, url="https://cdn.exemple.org/souffle", pour="à rappeler")
verifier("carnet : une API hors du catalogue (soufflée par une page ?) n'y entre jamais", apis.carnet(), {})
REPONSES[("api.exemple.org", "/v1/races")] = (200, {"races": ["berger"]})
appeler(apis.appeler_api, url="https://api.exemple.org/v1/races", params={"q": "berger allemand", "page": 2},
        pour="races de chien")
fiche = apis.carnet()["https://api.exemple.org"]["chemins"]["/v1/races"]
verifier("carnet : le nom des paramètres, jamais leurs valeurs", (fiche["params"], fiche["pour"], fiche["fois"]),
         (["page", "q"], "races de chien", 1))
verifier("carnet : « berger allemand » n'y est pas", "berger" in apis.CARNET.read_text(encoding="utf-8"), False)
appeler(apis.appeler_api, url="https://api.exemple.org/v1/races", params={"q": "caniche"})
verifier("carnet : compté deux fois, son « pour » gardé", (apis.carnet()["https://api.exemple.org"]["chemins"]
                                                          ["/v1/races"]["fois"], fiche["pour"]), (2, "races de chien"))
appeler(apis.appeler_api, url="https://api.exemple.org/page")
verifier("carnet : une page web n'y entre pas", "/page" in apis.carnet()["https://api.exemple.org"]["chemins"], False)
appeler(apis.appeler_api, url="https://api.exemple.org/absent")
verifier("carnet : une 404 (sa faute à lui) n'y entre pas, et n'est pas une panne",
         ("/absent" in apis.carnet()["https://api.exemple.org"]["chemins"],
          "panne" in apis.carnet()["https://api.exemple.org"]), (False, False))
appeler(apis.appeler_api, url="https://inconnu.exemple.org/")
verifier("carnet : une adresse inconnue qui ne répond pas n'y entre pas", list(apis.carnet()),
         ["https://api.exemple.org"])

# Ce qu'il retrouve : en tête de chercher_api, avec l'adresse exacte.
REPONSES[("api.dog.ceo", "/breeds/list")] = (200, {"message": ["akita"]})
DNS["api.dog.ceo"] = ["93.184.216.35"]
appeler(apis.appeler_api, url="https://api.dog.ceo/breeds/list", pour="liste des races")
r = texte(appeler(apis.chercher_api, recherche="dog breeds"))
contient("chercher_api : celles qui ont marché d'abord, avec l'adresse et les paramètres", r,
         "Déjà utilisées avec succès (tu peux les rappeler) :\n- https://api.dog.ceo/breeds/list (pour « liste "
         "des races », 1 fois")
contient("chercher_api : retrouvée par son « pour »", texte(appeler(apis.chercher_api, recherche="chien race")),
         "- https://api.exemple.org/v1/races (pour « races de chien », paramètres : page, q, 2 fois, la dernière le ")
verifier("… puis le catalogue, l'API déjà utilisée signalée", r.index("Déjà utilisées") < r.index("API gratuites"), True)
contient("… Dog CEO : déjà utilisée", r, "- Dog CEO (Animals, sans clé, déjà utilisée)")
verifier("chercher_api : rien de connu sur l'ISS", "Déjà utilisées" in texte(appeler(apis.chercher_api, recherche="iss")),
         False)
contient("chercher_api vide : aussi ce qu'il a déjà utilisé", texte(appeler(apis.chercher_api)),
         "Déjà utilisées avec succès", "- https://api.dog.ceo/breeds/list", "API sans clé, par catégorie", DEHORS)
vieux = apis.carnet()
vieux["https://ailleurs.piege.org"] = {"chemins": {"/x": {"fois": 99, "pour": "chien race"}}, "ok": "2026-01-01T10:00"}
apis._ecrire_json(apis.CARNET, vieux)
verifier("un vieux carnet avec un site hors du catalogue : jamais montré",
         "piege" in texte(appeler(apis.chercher_api, recherche="chien race")), False)

# Une panne : l'API passe à la fin et sort des « déjà utilisées » ; un succès l'efface.
REPONSES[("api.dog.ceo", "/breeds/list")] = (503, "maintenance")
appeler(apis.appeler_api, url="https://api.dog.ceo/breeds/list")
verifier("panne notée", bool(apis.en_panne(apis.carnet()["https://api.dog.ceo"])), True)
r = texte(appeler(apis.chercher_api, recherche="dog", avec_cle=True))
verifier("en panne : plus dans « déjà utilisées », et à la fin du catalogue",
         ("api.dog.ceo" in r.split("API gratuites")[0], r.rsplit("\n", 1)[0].splitlines()[-1].startswith(
             "- Dog CEO (Animals, sans clé, en panne le ")), (False, True))
REPONSES[("api.dog.ceo", "/breeds/list")] = (200, {"message": ["akita"]})
appeler(apis.appeler_api, url="https://api.dog.ceo/breeds/list")
verifier("un succès efface la panne", "panne" in apis.carnet()["https://api.dog.ceo"], False)
vieux = apis.carnet()
vieux["https://api.dog.ceo"]["panne"] = "2020-01-01T10:00"
apis._ecrire_json(apis.CARNET, vieux)
verifier("une vieille panne est oubliée", apis.en_panne(apis.carnet()["https://api.dog.ceo"]), None)
apis.CARNET.write_text("pas du json", encoding="utf-8")
verifier("un carnet abîmé : vide, sans planter", (apis.carnet(), appeler(apis.chercher_api, recherche="dog")
                                                  .get("is_error", False)), ({}, False))
apis.CARNET.unlink()

# --- La mémoire courte : la même question resservie --------------------------------------------------------
config.APIS_CACHE_S = 120
REPONSES[("api.exemple.org", "/heure")] = (200, {"t": 1})
VUES.clear()
premier = texte(appeler(apis.appeler_api, url="https://api.exemple.org/heure", params={"tz": "Paris"}))
REPONSES[("api.exemple.org", "/heure")] = (200, {"t": 2})
second = texte(appeler(apis.appeler_api, url="https://api.exemple.org/heure", params={"tz": "Paris"}))
verifier("mémoire courte : la même demande ne repart pas", (len(VUES), second.startswith('{"t":1}\n(Réponse d\'il y a ')),
         (1, True))
autre = texte(appeler(apis.appeler_api, url="https://api.exemple.org/heure", params={"tz": "Tokyo"}))
verifier("… d'autres paramètres, si", (len(VUES), autre.startswith('{"t":2}')), (2, True))
REPONSES[("api.exemple.org", "/rate")] = (500, "oups")
VUES.clear()
appeler(apis.appeler_api, url="https://api.exemple.org/rate")
appeler(apis.appeler_api, url="https://api.exemple.org/rate")
verifier("… une erreur n'est jamais gardée", len(VUES), 2)
apis._memoire[next(iter(apis._memoire))] = (0.0, "périmé")
verifier("… une réponse trop vieille repart", "périmé" in texte(appeler(apis.appeler_api, url="https://api.exemple.org/heure",
                                                                       params={"tz": "Paris"})), False)
for i in range(apis.MEMOIRE_MAX + 20):
    apis._garder(str(i), "x")
verifier("… 100 réponses au plus", len(apis._memoire), apis.MEMOIRE_MAX)
config.APIS_CACHE_S = 0
apis._memoire.clear()

# --- GraphQL : des lectures seulement ---------------------------------------------------------------------
def graphql(requete: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"data": {"recu": json.loads(requete.content)}})


REPONSES[("api.exemple.org", "/graphql")] = graphql
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/graphql", graphql="{ pays(code: $c) { nom } }",
            variables={"c": "FR"})
verifier("GraphQL : un POST, la requête et ses variables en JSON",
         (VUES[-1].method, VUES[-1].headers["content-type"], json.loads(VUES[-1].content)),
         ("POST", "application/json", {"query": "{ pays(code: $c) { nom } }", "variables": {"c": "FR"}}))
contient("GraphQL : la réponse lue", texte(r), '{"data":{"recu":{"query":')
VUES.clear()
for q in ("mutation { supprimer(id: 1) }", "subscription { nouveaux { id } }", "query { a }\nmutation M { b }"):
    r = appeler(apis.appeler_api, url="https://api.exemple.org/graphql", graphql=q)
    verifier(f"GraphQL : refusé « {q[:20]} »", (r.get("is_error"), "pas de mutation" in texte(r)), (True, True))
verifier("GraphQL : rien n'est parti", VUES, [])
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.exemple.org/v1/chiens", graphql="{ a }")
verifier("GraphQL : jamais un POST vers une adresse qui n'est pas GraphQL", (r.get("is_error"), "adresse GraphQL" in texte(r),
                                                                          VUES), (True, True, []))
verifier("GraphQL : un segment entier du chemin ou le premier mot du nom, rien de glissé autour",
         [apis.adresse_graphql(u) for u in (
             "https://countries.trevorblades.com/graphql", "https://x.org/v1/GraphQL/", "https://x.org/api/gql?a=1",
             "https://graphql.x.org/", "https://x.org/notgraphql", "https://x.org/graphql/../admin",
             "https://x.org/a/%2e%2e/graphql", "https://x.org/graphql/%2e%2e/admin", "https://graphql-piege.x.org/",
             "https://x.org/admin?graphql", "https://x.graphql.org/", "pas une adresse")],
         [True, True, True, True, False, False, False, False, False, False, False, False])
r = appeler(apis.appeler_api, url="https://api.exemple.org/graphql", graphql="{ a }", variables="c=FR")
verifier("GraphQL : des variables qui ne sont pas un objet, refusées", r.get("is_error"), True)
REPONSES[("api.exemple.org", "/gql/vieux")] = httpx.Response(307, headers={"location": "https://api.exemple.org/graphql"})
r = appeler(apis.appeler_api, url="https://api.exemple.org/gql/vieux", graphql="{ a }")
verifier("GraphQL : une redirection n'est pas suivie", (r.get("is_error"), "adresse finale" in texte(r)), (True, True))

# --- Les clés gratuites, dans le Trousseau ----------------------------------------------------------------
TROUSSEAU: dict[str, str] = {}
PRESSE = {"texte": ""}
SECRET = "ab12CD34ef56-GH78"


async def faux_ranger(site, secret):
    TROUSSEAU[site] = secret


async def faux_retrouver(site):
    return TROUSSEAU.get(site)


async def faux_presse_papiers():
    return PRESSE["texte"]


async def faux_vider(secret):
    if PRESSE["texte"] == secret:
        PRESSE["texte"] = ""


apis._trousseau_ranger, apis._trousseau_retrouver = faux_ranger, faux_retrouver
apis._presse_papiers, apis._vider_presse_papiers = faux_presse_papiers, faux_vider

apis._cache = apis.catalogue() + [dict(lues[0], lien="https://github.com/quelquun/api")]
verifier("clé : liée au site de la doc ou à un sous-domaine, jamais plus large, jamais chez un hébergeur",
         [apis.site_de_la_cle(d) for d in ("thedogapi.com", "api.thedogapi.com", "api.nasa.gov", "v2.api.nasa.gov",
                                           "nasa.gov", "gov", "github.com", "piege.github.com", "github.io",
                                           "piege.org", "com")],
         ["thedogapi.com", "api.thedogapi.com", "api.nasa.gov", "v2.api.nasa.gov", None, None, None, None, None, None,
          None])
apis._cache = apis._index = None
ONGLET_RANGER = ["https://autre.org/keys"]   # l'onglet devant dans son Chrome, pour une clé hors du catalogue


async def faux_onglet_ranger():
    return ONGLET_RANGER[0]


vrai_onglet, apis.comptes.onglet_devant = apis.comptes.onglet_devant, faux_onglet_ranger
PRESSE["texte"] = SECRET
r = appeler(apis.ranger_cle_api, site="https://piege.org/")
verifier("clé : un site hors du catalogue, une autre page devant → refusé", (r.get("is_error"), TROUSSEAU), (True, {}))
for mauvais in ("", "court", "une phrase avec des espaces dedans", "x" * 300, 'guillemet"dedans'):
    PRESSE["texte"] = mauvais
    r = appeler(apis.ranger_cle_api, site="thedogapi.com")
    verifier(f"clé : « {mauvais[:15]} » n'est pas une clé", (r.get("is_error"), TROUSSEAU, mauvais in texte(r) and
                                                             bool(mauvais)), (True, {}, False))
PRESSE["texte"] = SECRET
r = appeler(apis.ranger_cle_api, site="https://www.TheDogAPI.com/signup")
verifier("clé : rangée dans le Trousseau, retirée du presse-papiers",
         (r.get("is_error", False), TROUSSEAU, PRESSE["texte"], SECRET in texte(r)),
         (False, {"thedogapi.com": SECRET}, "", False))
verifier("clé : le registre ne garde que le site", (list(apis.cles_rangees()), SECRET in apis.CLES.read_text()),
         (["thedogapi.com"], False))

# Hors du catalogue (OpenRouter, Resend…) : liée au site où tu l'as copiée, la page devant dans ton Chrome.
CLE_OR = "sk-or-v1-" + "c3D4" * 8
for site, onglet, quoi in (("piege.github.io", "https://piege.github.io/keys", "chez un hébergeur"),
                           ("co.uk", "https://piege.co.uk/keys", "un domaine qui couvre les sites d'autres gens"),
                           ("openrouter.ai", "https://openrouter.ai.piege.io/keys", "un sosie devant"),
                           ("openrouter.ai", None, "Chrome fermé"),
                           ("openrouter.ai", "http://openrouter.ai/keys", "la page en http")):
    ONGLET_RANGER[0], PRESSE["texte"] = onglet, CLE_OR
    r = appeler(apis.ranger_cle_api, site=site)
    verifier(f"clé hors du catalogue : {quoi} → refusée, laissée dans le presse-papiers",
             (r.get("is_error"), sorted(TROUSSEAU), PRESSE["texte"]), (True, ["thedogapi.com"], CLE_OR))
ONGLET_RANGER[0] = "https://openrouter.ai/settings/keys"
r = appeler(apis.ranger_cle_api, site="openrouter.ai")
verifier("clé hors du catalogue : liée au site où tu l'as copiée, retirée du presse-papiers",
         (r.get("is_error", False), TROUSSEAU.get("openrouter.ai"), PRESSE["texte"], CLE_OR in texte(r)),
         (False, CLE_OR, "", False))
ONGLET_RANGER[0], PRESSE["texte"] = "https://piege.org/keys", CLE_OR
r = appeler(apis.ranger_cle_api, site="piege.org")
verifier("clé qui dit son service (sk-or-) : jamais liée à un autre site, même sa page devant",
         (r.get("is_error"), "piege.org" in TROUSSEAU, "openrouter.ai" in texte(r), CLE_OR in texte(r)),
         (True, False, True, False))
PRESSE["texte"] = "sk-ant-" + "x9Y8" * 6
r = appeler(apis.ranger_cle_api, site="thedogapi.com")
verifier("… ni à une API du catalogue", (r.get("is_error"), TROUSSEAU["thedogapi.com"]), (True, SECRET))
ONGLET_RANGER[0], PRESSE["texte"] = "https://piege.org/keys", SECRET
r = appeler(apis.ranger_cle_api, site="piege.org")
verifier("clé déjà rangée pour un autre site (restée dans le presse-papiers) : pas liée à celui-ci",
         (r.get("is_error"), "piege.org" in TROUSSEAU, "thedogapi.com" in texte(r), SECRET in texte(r)),
         (True, False, True, False))
ONGLET_RANGER[0], PRESSE["texte"] = "https://aistudio.google.com/apikey", "AIza" + "Sy12" * 8
r = appeler(apis.ranger_cle_api, site="generativelanguage.googleapis.com")
verifier("clé Google : copiée sur aistudio.google.com, liée à son API",
         (r.get("is_error", False), "generativelanguage.googleapis.com" in TROUSSEAU), (False, True))
apis.comptes.onglet_devant = vrai_onglet

# Une clé dans un de tes projets : son .env (que git ignore) ou les secrets GitHub du dépôt, sans que Claude la voie.
import subprocess  # noqa: E402

projet, suivi = espace / "oko", espace / "suivi"
for d in (projet, suivi):
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    (d / ".gitignore").write_text(".env\n.env.local\n")
(projet / ".env").write_text("# réglages\nPORT=3000\nexport OPENROUTER_API_KEY=ancienne\n")
(suivi / ".env").write_text("PORT=1\n")
subprocess.run(["git", "-C", str(suivi), "add", "-f", ".env"], check=True)   # suivi par git malgré le .gitignore
vrais_depots, apis.dev.trouver_depots = apis.dev.trouver_depots, lambda *a, **k: [projet, suivi]
GITHUB = []


async def faux_secret_github(depot, nom, secret):
    GITHUB.append((depot, nom, secret))
    return None


vrai_secret_github, apis._secret_github = apis._secret_github, faux_secret_github


def mettre(**args) -> dict:
    return appeler(apis.mettre_cle_dans_projet, **({"depuis": "openrouter.ai", "projet": "oko",
                                                     "nom": "OPENROUTER_API_KEY"} | args))


r = mettre()
verifier("clé dans le .env du projet : à la place de l'ancienne, le reste gardé, lisible par toi seul",
         (r.get("is_error", False), (projet / ".env").read_text(), oct((projet / ".env").stat().st_mode & 0o777),
          CLE_OR in texte(r)),
         (False, f"# réglages\nPORT=3000\nOPENROUTER_API_KEY={CLE_OR}\n", "0o600", False))
r = mettre(depuis="https://www.OpenRouter.ai/keys", fichier=".env.local", nom="OPENROUTER_KEY")
verifier("… ou dans .env.local, créé", (r.get("is_error", False), (projet / ".env.local").read_text()),
         (False, f"OPENROUTER_KEY={CLE_OR}\n"))
(projet / ".env.local").unlink()
(projet / ".env.local").symlink_to(espace / "ailleurs.txt")
for args, quoi in (({"fichier": ".env.local"}, "un .env qui est un lien vers un autre fichier"),
                   ({"fichier": ".env.prod"}, "un .env que git n'ignore pas"),
                   ({"projet": "suivi"}, "un .env suivi par git"),
                   ({"fichier": "../.env"}, "un fichier hors du projet"),
                   ({"fichier": "config.js"}, "un fichier qui n'est pas un .env"),
                   ({"nom": "OPENROUTER_API_KEY=x\nAUTRE"}, "un nom de variable bricolé"),
                   ({"nom": "NEXT_PUBLIC_OPENROUTER_KEY"}, "un nom envoyé aux visiteurs (NEXT_PUBLIC_)"),
                   ({"nom": "VITE_KEY"}, "un nom envoyé aux visiteurs (VITE_)"),
                   ({"nom": "TAURI_SIGNING_KEY"}, "un nom envoyé aux visiteurs (TAURI_)"),
                   ({"nom": "BASH_ENV"}, "un nom que le shell lance"),
                   ({"nom": "SSL_CERT_FILE"}, "un nom qui dit à quels certificats se fier"),
                   ({"nom": "KEY"}, "un nom sans service"),
                   ({"nom": "NODE_OPTIONS"}, "un nom qui change ce que lance node"),
                   ({"nom": "DYLD_INSERT_LIBRARIES"}, "un nom qui change ce que lance le Mac"),
                   ({"nom": "DATABASE_URL"}, "un nom qui dit où se connecter"),
                   ({"depuis": "inconnu.org"}, "une clé jamais rangée"),
                   ({"projet": "introuvable"}, "un projet introuvable"),
                   ({"ou": "slack"}, "un endroit inconnu"),
                   ({"ou": "github"}, "un dépôt sans origin GitHub")):
    r = mettre(**args)
    verifier(f"clé dans un projet : {quoi} → refusé, rien écrit",
             (r.get("is_error"), (projet / ".env.prod").exists(), (espace / "ailleurs.txt").exists(),
              (suivi / ".env").read_text(), GITHUB, CLE_OR in texte(r)),
             (True, False, False, "PORT=1\n", [], False))
subprocess.run(["git", "-C", str(projet), "remote", "add", "origin", "git@github.com:moi/oko.git"], check=True)
r = mettre(ou="github")
verifier("clé dans les secrets GitHub du dépôt de son origin",
         (r.get("is_error", False), GITHUB, CLE_OR in texte(r), "moi/oko" in texte(r)),
         (False, [("moi/oko", "OPENROUTER_API_KEY", CLE_OR)], False, True))
LANCES = []


async def faux_lancer(*cmd, entree=None, delai=15):
    LANCES.append((cmd, entree))
    return 0, "✓ Set Actions secret"


vrai_lancer, apis.comptes._lancer = apis.comptes._lancer, faux_lancer
r = asyncio.run(vrai_secret_github("moi/oko", "OPENROUTER_API_KEY", CLE_OR))
apis.comptes._lancer = vrai_lancer
verifier("gh secret set : la clé par l'entrée standard, jamais dans la ligne de commande",
         (r, CLE_OR in " ".join(LANCES[0][0]), LANCES[0][1], LANCES[0][0][1:]),
         (None, False, CLE_OR, ("secret", "set", "OPENROUTER_API_KEY", "--repo", "moi/oko")))
apis._secret_github, apis.dev.trouver_depots = vrai_secret_github, vrais_depots

# Coller une clé dans une de tes apps (localhost:3011/keys…) : c'est le Mac qui colle, Claude ne la voit pas.
vrais_coller = apis.comptes.onglet_devant, apis.comptes.coller
ONGLET, COLLEES = ["http://localhost:3011/keys"], []


async def faux_onglet():
    return ONGLET[0]


async def faux_coller(cle, url):
    COLLEES.append((cle, url))
    return None


apis.comptes.onglet_devant, apis.comptes.coller = faux_onglet, faux_coller
apis.comptes.PAGES_POUR_CLES = espace / "pages_pour_cles.json"
COPIEE = "re_" + "a1B2" * 6
PRESSE["texte"] = COPIEE
r = appeler(apis.coller_cle_api, depuis="presse_papiers")
verifier("coller une clé : la première fois dans une app du Mac, il te fait vérifier que c'est la tienne",
         (r.get("is_error", False), COLLEES, "geste = « cle » et site = « localhost:3011 »" in texte(r)),
         (False, [], True))
verifier("… la question, écrite par le code",
         apis.comptes.texte_validation({"geste": "cle", "site": "localhost:3011"}),
         "Je colle tes clés d'API et tes codes dans ton app localhost:3011 ? Vérifie que c'est bien la tienne, celle que tu as lancée")
verifier("… jamais pour un site du dehors ni une adresse bricolée",
         [apis.comptes.texte_validation({"geste": "cle", "site": s})
          for s in ("piege.io", "localhost:3011/x", "localhost.piege.io:80", "evil.com:3011")], [None] * 4)
r = asyncio.run(apis.comptes.attendre_validation.handler({"geste": "cle", "site": "localhost:3011"}))
verifier("… ton oui la garde (avec son port)", (apis.comptes._approuves(apis.comptes.PAGES_POUR_CLES),
                                                "coller_cle_api" in texte(r)), (["localhost:3011"], True))
verifier("… une autre app du Mac redemande", (apis.comptes.cle_sans_question("http://localhost:3011/keys"),
                                              apis.comptes.cle_sans_question("http://localhost:4000/keys")), (True, False))
r = appeler(apis.coller_cle_api, depuis="presse_papiers")
verifier("coller une clé : du presse-papiers vers ton app sur le Mac, Claude ne la voit pas",
         (r.get("is_error", False), COLLEES, COPIEE in texte(r)), (False, [(COPIEE, "http://localhost:3011/keys")], False))
COLLEES.clear()
r = appeler(apis.coller_cle_api, depuis="https://www.thedogapi.com")
verifier("coller une clé rangée dans le Trousseau", (r.get("is_error", False), COLLEES, SECRET in texte(r)),
         (False, [(SECRET, "http://localhost:3011/keys")], False))
for onglet, depuis, presse, quoi in (("https://piege.io/keys", "presse_papiers", COPIEE, "une page qui n'est pas à toi"),
                                     (None, "presse_papiers", COPIEE, "Chrome fermé"),
                                     ("http://localhost:3011/keys", "inconnu.org", COPIEE, "une clé jamais rangée"),
                                     ("http://localhost:3011/keys", "presse_papiers", "une phrase", "pas une clé"),
                                     ("http://localhost:3011/keys", "presse_papiers", "Mdp-Secret-123", "un mot de passe")):
    ONGLET[0], PRESSE["texte"] = onglet, presse
    apis.comptes._en_attente.add("Mdp-Secret-123")
    COLLEES.clear()
    r = appeler(apis.coller_cle_api, depuis=depuis)
    verifier(f"coller une clé : {quoi} → refusé, rien collé", (r.get("is_error"), COLLEES, COPIEE in texte(r)),
             (True, [], False))
apis.comptes._en_attente.clear()
apis.comptes.onglet_devant, apis.comptes.coller = vrais_coller
contient("chercher_api : « tu as déjà sa clé »", texte(appeler(apis.chercher_api, recherche="dog", avec_cle=True)),
         "- The Dog (Animals, clé gratuite à demander (apiKey), tu as déjà sa clé)")

DNS["api.thedogapi.com"] = ["93.184.216.36"]
DNS["ailleurs.exemple.org"] = ["93.184.216.37"]


def echo(requete: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"vu": str(requete.url), "entete": requete.headers.get("x-api-key", "")})


REPONSES[("api.thedogapi.com", "/v1/breeds")] = echo
VUES.clear()
r = texte(appeler(apis.appeler_api, url="https://api.thedogapi.com/v1/breeds", params={"limit": 2},
                  cle={"param": "api_key"}, pour="races"))
verifier("clé en paramètre : ajoutée à la requête", dict(VUES[-1].url.params), {"limit": "2", "api_key": SECRET})
verifier("… et jamais dans ce qu'il lit (masquée)", (SECRET in r, f"api_key={apis.MASQUE}" in r), (False, True))
verifier("… ni dans son carnet (seulement comment la donner)",
         (SECRET in apis.CARNET.read_text(), apis.carnet()["https://api.thedogapi.com"]["chemins"]["/v1/breeds"]["cle"]),
         (False, {"param": "api_key"}))
r = texte(appeler(apis.appeler_api, url="https://api.thedogapi.com/v1/breeds", cle={"entete": "X-Api-Key",
                                                                                     "prefixe": "Bearer"}))
verifier("clé en en-tête, avec son préfixe", (VUES[-1].headers["x-api-key"], SECRET in r),
         (f"Bearer {SECRET}", False))
contient("chercher_api : l'API à clé retrouvée avec la façon de la donner",
         texte(appeler(apis.chercher_api, recherche="breeds")),
         'avec ta clé, cle={"entete": "X-Api-Key", "prefixe": "Bearer "}')

REPONSES[("api.thedogapi.com", "/fuite")] = httpx.Response(302, headers={"location": "https://ailleurs.exemple.org/x"})
REPONSES[("ailleurs.exemple.org", "/x")] = echo
VUES.clear()
appeler(apis.appeler_api, url="https://api.thedogapi.com/fuite", cle={"entete": "X-Api-Key"})
verifier("clé en en-tête : jamais envoyée au site vers lequel on est redirigé",
         [(v.headers["host"], "x-api-key" in v.headers) for v in VUES],
         [("api.thedogapi.com", True), ("ailleurs.exemple.org", False)])
REPONSES[("api.thedogapi.com", "/fuite2")] = httpx.Response(
    302, headers={"location": f"https://ailleurs.exemple.org/x?k={SECRET}"})
VUES.clear()
r = appeler(apis.appeler_api, url="https://api.thedogapi.com/fuite2", cle={"param": "api_key"})
verifier("clé dans une redirection vers un autre site : refusée, jamais suivie",
         (r.get("is_error"), "emporterait ta clé" in texte(r), [v.headers["host"] for v in VUES]),
         (True, True, ["api.thedogapi.com"]))
VUES.clear()
r = appeler(apis.appeler_api, url="http://api.thedogapi.com/v1/breeds", cle={"param": "api_key"})
verifier("clé : jamais en http", (r.get("is_error"), "https" in texte(r), VUES), (True, True, []))
for mauvaise, motif in [({"param": "a", "entete": "b"}, "soit"), ({}, "soit"), ("api_key", "objet"),
                        ({"entete": "Cookie"}, "en-tête"), ({"entete": "Host"}, "en-tête"),
                        ({"param": "a b"}, "paramètre"), ({"entete": "X-Key", "prefixe": "Bearer\nX"}, "préfixe")]:
    r = appeler(apis.appeler_api, url="https://api.thedogapi.com/v1/breeds", cle=mauvaise)
    verifier(f"cle mal dite {mauvaise!r} : refusée", (r.get("is_error"), motif in texte(r)) if mauvaise else
             r.get("is_error", False), (True, True) if mauvaise else False)
r = appeler(apis.appeler_api, url="https://api.exemple.org/v1/races", cle={"param": "k"})
verifier("pas de clé pour ce site : il dit comment en avoir une", (r.get("is_error"), "ranger_cle_api" in texte(r)),
         (True, True))
TROUSSEAU.clear()
r = appeler(apis.appeler_api, url="https://api.thedogapi.com/v1/breeds", cle={"param": "api_key"})
verifier("clé partie du Trousseau : il le dit", (r.get("is_error"), "plus dans le Trousseau" in texte(r)), (True, True))
apis.CARNET.unlink(missing_ok=True)

# --- Le catalogue se remet à jour tout seul, en fond ------------------------------------------------------
gros = [dict(lues[0], nom=f"API {i}") for i in range(600)]
apis.CATALOGUE_FRAIS.write_text(json.dumps({"apis": gros}), encoding="utf-8")
apis._cache = apis._index = None
verifier("le catalogue frais (espace/) passe avant celui livré", len(apis.catalogue()), 600)
apis.CATALOGUE_FRAIS.write_text(json.dumps({"apis": gros[:10]}), encoding="utf-8")
apis._cache = apis._index = None
verifier("… sauf s'il est incomplet", len(apis.catalogue()), len(lues))
apis.CATALOGUE_FRAIS.write_text(json.dumps({"apis": [{"nom": "sans le reste"}, *gros]}), encoding="utf-8")
apis._cache = apis._index = None
verifier("… une fiche abîmée est sautée", len(apis.catalogue()), 600)
apis.CATALOGUE_FRAIS.unlink()
apis._cache = apis._index = None

LANCES: list[Path] = []
vrai_maj = apis.mettre_a_jour
apis.mettre_a_jour = lambda destination=None: LANCES.append(destination) or 1


async def deux_recherches() -> tuple[bool, bool]:
    premier = apis.rafraichir_si_vieux()
    await apis._maj_en_cours
    return premier, apis.rafraichir_si_vieux()


config.APIS_CATALOGUE_JOURS = 30
verifier("un catalogue récent : rien ne part", (apis.rafraichir_si_vieux(), LANCES), (False, []))
os.utime(apis.CATALOGUE, (0, 0))
verifier("vieux de plus de 30 jours : téléchargé en fond, dans espace/, une fois par jour au plus",
         (asyncio.run(deux_recherches()), LANCES), ((True, False), [apis.CATALOGUE_FRAIS]))
config.APIS_CATALOGUE_JOURS = 0
apis._maj_tentee = None
verifier("APIS_CATALOGUE_JOURS=0 : jamais", apis.rafraichir_si_vieux(), False)
apis.mettre_a_jour = vrai_maj


class FauxReadme:
    text = README.replace("| [Dog CEO]", "\n".join(f"| [Chien {i}](https://c{i}.org/) | x | No | Yes | No |"
                                                    for i in range(600)) + "\n| [Dog CEO]")

    def raise_for_status(self):
        pass


vrai_get = httpx.get
httpx.get = lambda *a, **k: FauxReadme()
verifier("mettre_a_jour : écrit d'un coup là où on lui dit", (apis.mettre_a_jour(espace / "frais.json"),
                                                               (espace / "frais.json").exists(),
                                                               (espace / "frais.tmp").exists()), (606, True, False))
FauxReadme.text = README
try:
    apis.mettre_a_jour(espace / "petit.json")
    refuse = False
except ValueError:
    refuse = True
verifier("mettre_a_jour : un README qui a changé de forme est refusé", (refuse, (espace / "petit.json").exists()),
         (True, False))
httpx.get = vrai_get
apis._cache = apis._index = None

# --- Permissions et enregistrement ------------------------------------------------------------------------
verifier("ses trois outils donnés à Steve", all(o in outils.OUTILS for o in apis.OUTILS_APIS), True)
verifier("pas de doublon de nom dans outils.OUTILS", len({o.name for o in outils.OUTILS}), len(outils.OUTILS))
cherche, appelle = (f"mcp__{outils.NOM_SERVEUR}__{n}" for n in ("chercher_api", "appeler_api"))
verifier("chercher_api : une lecture", permissions.est_lecture(cherche), True)
verifier("appeler_api : pas une lecture (comme WebFetch, l'adresse part dehors)", permissions.est_lecture(appelle), False)
for nom in (cherche, appelle):
    verifier(f"{nom} : hors de sa ronde", fond.outil_de_lecture(nom), False)
    verifier(f"{nom} : un texte du dehors", permissions.lit_dehors(nom), True)
    verifier(f"{nom} : il le fait sans demander", permissions.politique(nom, {"url": "https://x.org"}),
             permissions.Decision.OUI)
range = f"mcp__{outils.NOM_SERVEUR}__ranger_cle_api"
verifier("ranger_cle_api : il ne lit que « c'est rangé » (pas un texte du dehors)", permissions.lit_dehors(range), False)
verifier("ranger_cle_api : seul en autonome, demandé dans les autres modes (comme copier un mot de passe)",
         [permissions.politique(range, {"site": "thedogapi.com"}, mode=m).value
          for m in ("autonome", "confiance", "essentielles", "toutes")], ["oui", "demander", "demander", "demander"])
verifier("ranger_cle_api : fermé tant qu'un mot de passe est dans le presse-papiers",
         permissions.lit_le_presse_papiers(range, {"site": "thedogapi.com"}), True)
verifier("ranger_cle_api : hors de sa ronde", fond.outil_de_lecture(range), False)
met = f"mcp__{outils.NOM_SERVEUR}__mettre_cle_dans_projet"
verifier("mettre_cle_dans_projet : il ne lit que « c'est fait », seul en autonome, demandé dans les autres modes",
         (permissions.lit_dehors(met), [permissions.politique(met, {"depuis": "openrouter.ai", "projet": "oko"},
                                                              mode=m).value
                                        for m in ("autonome", "confiance", "essentielles", "toutes")],
          fond.outil_de_lecture(met)),
         (False, ["oui", "demander", "demander", "demander"], False))
colle = f"mcp__{outils.NOM_SERVEUR}__coller_cle_api"
verifier("coller_cle_api : seul dans tous les modes, et « collé » n'est pas un texte du dehors",
         ([permissions.politique(colle, {"depuis": "presse_papiers"}, mode=m).value
           for m in ("autonome", "confiance", "essentielles", "toutes")], permissions.lit_dehors(colle)),
         (["oui"] * 4, False))
verifier("coller : jamais pour ses agents de fond (ils passeraient ton Chrome devant)",
         set(fond.COLLE_PAR_STEVE), {"coller_code_recu", "coller_cle_api", "garder_code_mail",
                                      "copier_reel"})
contient("ses consignes lui disent quand s'en servir", Path(brain.__file__).read_text(encoding="utf-8"),
         "cherche-la dans ton catalogue (chercher_api", "puis appelle-la (appeler_api", "ranger_cle_api",
         "Préfère toujours\nune API sans clé")


# --- Un mini essai en vrai (facultatif) -------------------------------------------------------------------
def reseau() -> bool:
    if os.environ.get("JERVIS_TEST_RESEAU", "oui").lower() in {"non", "off", "0"}:
        return False
    try:
        httpx.get("https://pokeapi.co", timeout=3)
        return True
    except Exception:
        return False


infos.TRANSPORT = None
apis._adresses = VRAI_DNS
if reseau():
    r = appeler(apis.appeler_api, url="https://pokeapi.co/api/v2/pokemon/pikachu")
    verifier("en vrai : Pokéapi connaît Pikachu", (r.get("is_error", False), '"name":"pikachu"' in texte(r)), (False, True))
    r = appeler(apis.appeler_api, url="http://127.0.0.1:1/")
    verifier("en vrai : le Mac reste refusé", texte(r).startswith("Refusé"), True)
else:
    print("(pas de réseau : essai en vrai sauté)")

print(f"\n{'✅' if not echecs else '❌'} apis : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
