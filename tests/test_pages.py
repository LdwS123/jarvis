"""lire_page : une page web en Markdown, nettoyée sur le Mac (pages.py). Rien ne sort : le réseau est un faux.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_pages.py
"""

import asyncio
import os
import threading
import time

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

import httpx  # noqa: E402

from jervis import apis, config, fond, infos, leger, outils, pages  # noqa: E402
from jervis.permissions import lit_dehors  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


LONG = "Le chat dort sur le tapis du salon, et personne n'ose le réveiller. " * 8
PAGE = f"""<html><head><title>Le chat | Blog</title><style>.a{{}}</style></head><body>
<nav>Accueil Boutique</nav><header>Bandeau</header><main><article><h1>Le chat</h1><p>{LONG}</p>
<ul><li>un</li><li>deux</li></ul><pre><code>x = a_b * 2</code></pre><p>Voir <a href="/suite">la suite</a>.</p>
<div aria-hidden="true">Caché</div></article></main><script>alert(1)</script><footer>Mentions</footer></body></html>"""

md = pages.en_markdown(PAGE.encode(), "text/html; charset=utf-8", "https://blog.exemple/chat")
verifier("texte : le titre, les listes, le code tel quel", ("# Le chat" in md, "- un" in md, "x = a_b * 2" in md), (True,) * 3)
verifier("texte : ni menu, ni bandeau, ni script, ni pied, ni caché",
         [m for m in ("Boutique", "Bandeau", "alert", "Mentions", "Caché") if m in md], [])
verifier("liens : le texte seul par défaut", ("la suite" in md, "/suite" in md), (True, False))
verifier("liens : à la demande, avec leur adresse entière", "(https://blog.exemple/suite)" in
         pages.en_markdown(PAGE.encode(), "text/html", "https://blog.exemple/chat", liens=True), True)
verifier("encodage : celui de la page", "réveiller" in
         pages.en_markdown(PAGE.encode("latin-1"), "text/html; charset=iso-8859-1"), True)
petit = f"<body><article>Pub</article><div><p>{LONG}</p></div></body>"
verifier("un petit <article> à côté du texte ne le cache pas", "Le chat dort" in pages.en_markdown(petit.encode(), ""), True)

langues = "<ul>" + "<li><a href=/x>Français</a></li>" * 12 + "</ul>"
verifier("une liste de petits liens est un menu, sauf si on veut les liens",
         ["Français" in pages.en_markdown(f"<body><main>{langues}<p>{LONG}</p></main></body>".encode(), "", liens=v) for v in (False, True)],
         [False, True])

DNS = {"blog.exemple": ["93.184.216.34"], "chez.moi": ["192.168.1.10"]}


async def faux_dns(hote: str, _port: int) -> list[str]:
    return DNS[hote]
apis._adresses = faux_dns
VUES: list[str] = []


def repondre(requete: httpx.Request) -> httpx.Response:
    VUES.append(requete.url.path)
    html = {"content-type": "text/html; charset=utf-8"}
    match requete.url.path:
        case "/chat":
            return httpx.Response(200, content=PAGE.encode(), headers=html)
        case "/js":
            return httpx.Response(200, content=b"<html><body><div id=root></div></body></html>", headers=html)
        case "/long":
            return httpx.Response(200, content=("<body><p>" + "mot " * 20_000 + "</p></body>").encode(), headers=html)
        case "/dedans":
            return httpx.Response(302, headers={"location": "http://chez.moi/"})
        case "/texte":
            return httpx.Response(200, text="# Bonjour")
        case "/image":
            return httpx.Response(200, content=b"\x89PNG", headers={"content-type": "image/png"})
    return httpx.Response(403, text="non")
infos.TRANSPORT = httpx.MockTransport(repondre)


def lire(url: str, **args) -> tuple[str, bool]:
    r = asyncio.run(pages.lire_page.handler({"url": url, **args}))
    return r["content"][0]["text"], bool(r.get("is_error"))


t, erreur = lire("blog.exemple/chat")
verifier("outil : la page, et le rappel que c'est écrit par d'autres", ("Le chat dort" in t, infos.DU_DEHORS in t, erreur),
         (True, True, False))
lire("https://blog.exemple/chat")
verifier("outil : relue de mémoire, pas téléchargée deux fois", VUES.count("/chat"), 1)
verifier("outil : une page en JavaScript le dit", "JavaScript" in lire("https://blog.exemple/js")[0], True)
t, _ = lire("https://blog.exemple/long")
verifier("outil : une longue page se lit par morceaux", f"debut={config.LECTURE_MAX}]" in t, True)
verifier("outil : la suite, puis la fin", ("mot" in lire("https://blog.exemple/long", debut=config.LECTURE_MAX)[0],
                                          lire("https://blog.exemple/long", debut=999_999)[1]), (True, True))
verifier("outil : du texte brut tel quel", lire("https://blog.exemple/texte")[0].startswith("# Bonjour"), True)
verifier("outil : une image n'est que décrite", "image/png" in lire("https://blog.exemple/image")[0], True)
t, erreur = lire("https://blog.exemple/ferme")
verifier("outil : un site qui refuse → un navigateur", ("403" in t, "navigateur" in t, erreur), (True, True, True))
debut = time.monotonic()
md = pages.en_markdown(b"<body><pre>x" + b" " * 300_000 + b"y  \nfin</pre></body>", "text/html")
verifier("300 000 espaces à la suite : lu tout de suite", (time.monotonic() - debut < 5, "y\nfin" in md), (True, True))

for url in ("http://127.0.0.1:8765/", "http://chez.moi/", "https://blog.exemple/dedans", "file:///etc/passwd", ""):
    t, erreur = lire(url)
    verifier(f"jamais sur le Mac ni ton réseau : {url or 'vide'}", (t.startswith("Refusé"), erreur), (True, True))

verifier("branché : chez Steve et sous la main des agents", (pages.lire_page in outils.OUTILS, "lire_page" in leger.SOUS_LA_MAIN),
         (True, True))
verifier("ce qu'il lit vient du dehors", lit_dehors("mcp__jervis__lire_page"), True)
verifier("hors de la ronde, comme les autres outils d'infos", any("lire_page" in n for n in fond.Taches._INFOS)
         if hasattr(fond.Taches, "_INFOS") else any("lire_page" in n for n in fond._INFOS), True)

print(f"\n{'✅' if not echecs else '❌'} pages : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
