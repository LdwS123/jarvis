"""Un CAPTCHA dans le navigateur invisible d'un agent : la fenêtre s'ouvre, tu le fais, il repart (navigateur_visible.py).

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_navigateur_visible.py

Rien ne se lance : la session de l'agent, la liste des programmes, la page et les notifications sont des faux.
"""

import asyncio
import json
import os
import threading
from datetime import datetime
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import attente, brain, config, fond, outils  # noqa: E402
from jervis import navigateur_visible as nv  # noqa: E402
from jervis import permissions  # noqa: E402
from jervis.permissions import lit_dehors  # noqa: E402

VRAI_DOSSIER = nv.DOSSIER
nv.DOSSIER = outils._TEMP / "navigateurs"   # rien dans ton vrai espace/

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


BASCULES: list[tuple[int, bool]] = []
DITS: list[str] = []
DEVANT: list[int] = []
PAGES: list = []   # ce que montre sa fenêtre, à chaque regard (la dernière reste)
PS = {"lignes": ""}


class Client:
    def __init__(self, tache, casse: bool = False):
        self.tache, self.casse = tache, casse

    async def reconnect_mcp_server(self, nom: str) -> None:
        assert nom == outils.NOM_NAVIGATEUR
        reglage = json.loads(self.tache.reglage_nav.read_text())
        BASCULES.append((self.tache.numero, reglage["browser"]["launchOptions"]["headless"]))
        if self.casse:
            raise RuntimeError("non")


def agent(numero: int, casse: bool = False) -> fond.Tache:
    t = fond.Tache(numero, "t", datetime.now(), profil=outils._TEMP / f"profil-fond-{numero}")
    t.reglage_nav = nv.preparer(numero)
    t.client = Client(t, casse)
    return t


def invisible(t) -> bool:
    return json.loads(t.reglage_nav.read_text())["browser"]["launchOptions"]["headless"]


async def montrer(t, etape: str, site: str = "reddit.com") -> tuple[str, bool]:
    r = await nv.outils_de(t)[0].handler({"etape": etape, "site": site})
    return r["content"][0]["text"], bool(r.get("is_error"))


async def faux_lancer(*cmd, delai=0) -> tuple[int, bytes]:
    return 0, PS["lignes"].encode()


async def faux_prevenir(texte: str, cle: str) -> str:
    DITS.append(texte)
    return "prévenu"


async def rien() -> float:
    return 100.0


async def present() -> bool:
    return False


async def vite(_s: float) -> None:
    await asyncio.sleep(0)


def page(titre: str, *elements, url: str | None = "https://www.reddit.com/register") -> tuple:
    return url, [("AXWebArea", "", titre, None), *elements]


def faux_lire(pid: int):
    return PAGES.pop(0) if len(PAGES) > 1 else PAGES[0] if PAGES else None


attente.LANCER, attente.prevenir, attente.inactif_depuis = faux_lancer, faux_prevenir, rien
attente.absent, attente.ATTENDRE = present, vite
nv.LIRE, nv.DEVANT = faux_lire, lambda pid: bool(DEVANT.append(pid)) or True
config.ATTENTE_TELEPHONE_S, config.ATTENTE_MAX_S, nv.REGARD_S = 0.05, 0.1, 0.05

CASE = ("AXCheckBox", "", "Je ne suis pas un robot", 0)
COCHEE = ("AXCheckBox", "", "Je ne suis pas un robot", 1)
verifier("la page factice : un CAPTCHA, puis coché", (attente.etat_page(page("R", CASE)[1])["captcha"],
                                                    attente.etat_page(page("R", COCHEE)[1])["passe"]), (True, True))


def lancer_ps(t) -> None:
    PS["lignes"] = (f"  70 /Chromium --type=renderer --user-data-dir={t.profil}\n"
                    f"  71 /Chromium --user-data-dir={t.profil}2 --x\n  72 /Chromium --user-data-dir={t.profil} --x\n")


async def scenario() -> None:
    a, b = agent(1), agent(2)
    lancer_ps(a)
    verifier("pid : le sien, ni un programme d'à côté ni l'agent 12", await nv._pid(a), 72)
    verifier("au départ : invisible", invisible(a), True)
    verifier("attendre sans avoir ouvert : refusé", (await montrer(a, "attendre"))[1], True)
    verifier("un site vide : refusé", (await montrer(a, "ouvrir", ""))[1], True)

    t, erreur = await montrer(a, "ouvrir")
    verifier("ouvrir : son navigateur redémarre avec une fenêtre", (BASCULES, erreur, "browser_navigate" in t),
             ([(1, False)], False, True))
    t, _ = await montrer(b, "ouvrir")
    verifier("une seule fenêtre à la fois : l'autre patiente", ("Un autre" in t, invisible(b)), (True, True))

    PAGES[:] = [page("Reddit", CASE), page("Reddit", CASE), page("Reddit", COCHEE)]
    t, _ = await montrer(a, "attendre")
    verifier("attendre : prévenu une fois, la fenêtre devant", (len(DITS), DEVANT), (1, [72]))
    verifier("attendre : coché → l'agent reprend", "Le CAPTCHA est passé" in t, True)
    verifier("attendre : plus rien ne t'attend", [c for c in attente._ACTIFS if c.startswith("agent-")], [])

    PAGES[:] = [page("Reddit", CASE), page("Reddit")]
    verifier("attendre : le CAPTCHA disparaît", "parti" in (await montrer(a, "attendre"))[0], True)
    PAGES[:] = [page("(1) Reddit"), page("(2) Reddit"), page("Accueil")]
    verifier("attendre : page inconnue, elle change de titre", "à la suite" in (await montrer(a, "attendre"))[0], True)

    DITS.clear()
    PAGES[:] = [page("Reddit", CASE)]
    t, _ = await montrer(a, "attendre")
    verifier("rien ne bouge : il rappelle, sans y toucher", ("Rien n'a encore bougé" in t, "sans y toucher" in t), (True, True))
    await montrer(a, "attendre")
    verifier("au rappel : pas de deuxième notification", len(DITS), 1)
    verifier("« qu'est-ce qui m'attend ? » le connaît", "agent-1-reddit.com" in attente._ACTIFS, True)

    async def aucun_onglet() -> dict:
        return {}
    DEVANT.clear()
    vrais, attente.onglets = attente.onglets, aucun_onglet
    verifier("« montre-moi le CAPTCHA » : sa fenêtre passe devant", (await attente.montrer("captcha"), DEVANT), ("", [72]))
    attente.onglets = vrais

    # L'agent se trompe de site (une page l'a trompé) : ta fenêtre ne passe pas devant, tu n'es pas prévenu
    for url, dit in (("https://reddit.com.piege.example/login", "reddit.com.piege.example"), ("about:blank", "une page vide")):
        attente._DEBUTS.clear(), DITS.clear(), DEVANT.clear()
        PAGES[:] = [page("Reddit", CASE, url=url)]
        t, erreur = await montrer(a, "attendre")
        verifier(f"un autre site que celui annoncé ({dit}) : ni devant, ni prévenu",
                 (erreur, f"montre {dit}, pas reddit.com" in t, DITS, DEVANT), (True, True, [], []))
        verifier("… ni quand tu le demandes", (await nv._passer_devant(a, "reddit.com"), DEVANT), (False, []))
    PAGES[:] = [page("Reddit", url="https://old.reddit.com/")]
    await montrer(a, "attendre")
    verifier("le bon site, sans CAPTCHA reconnu : prévenu, sans passer devant", (len(DITS), DEVANT), (1, []))
    attente._DEBUTS.clear(), DITS.clear()
    PAGES[:] = [page("Reddit", CASE, url=None)]
    await montrer(a, "attendre")
    verifier("adresse illisible : dite pas vérifiée, sans passer devant", ("pas pu lire l'adresse" in DITS[0], DEVANT), (True, []))
    attente._DEBUTS.clear()
    PAGES[:] = [None, None, page("Piège", CASE, url="https://piege.example/")]
    verifier("illisible, puis un autre site : dit aussi", (await montrer(a, "attendre"))[1], True)
    PAGES[:] = [page("Reddit", CASE), page("Reddit", CASE), page("Accueil", url="https://autre.example/")]
    verifier("le CAPTCHA fait, la page part ailleurs : c'est la suite", (await montrer(a, "attendre"))[1], False)

    PAGES.clear()
    verifier("page illisible : l'agent regarde lui-même", "browser_snapshot" in (await montrer(a, "attendre"))[0], True)
    # Mac verrouillé : macOS cache les fenêtres. Il attend ton retour, au lieu de rendre la main à l'agent.
    async def verrou() -> bool:
        return True
    vrai_verrou, attente.ecran_verrouille = attente.ecran_verrouille, verrou
    t, _ = await montrer(a, "attendre")
    verifier("verrouillé : dit, sans faire regarder l'agent", ("verrouillé" in t, "browser_snapshot" in t), (True, False))
    PAGES[:] = [None, None, page("Reddit", CASE), page("Reddit", COCHEE)]
    verifier("verrouillé, puis tu reviens et tu coches : il reprend",
             "Le CAPTCHA est passé" in (await montrer(a, "attendre"))[0], True)
    attente.ecran_verrouille = vrai_verrou
    PAGES.clear()
    garde, config.ATTENTE_GESTE_TOTAL_S = config.ATTENTE_GESTE_TOTAL_S, 0
    attente._DEBUTS.clear()
    t, _ = await montrer(a, "attendre")
    config.ATTENTE_GESTE_TOTAL_S = garde
    verifier("trop long : dans le compte rendu, sans contourner", ("compte rendu" in t, "contourne pas" in t), (True, True))

    await montrer(a, "refermer")
    verifier("refermer : invisible, la place est libre", (BASCULES[-1], nv._OUVERTE["tache"], dict(attente.DEVANT)),
             ((1, True), None, {}))
    await montrer(b, "ouvrir")
    verifier("l'autre agent ouvre la sienne", BASCULES[-1], (2, False))
    nv.rendre(a)
    verifier("un agent qui finit ne ferme pas la fenêtre d'un autre", nv._OUVERTE["tache"] is b, True)
    nv.rendre(b)
    verifier("coupé fenêtre ouverte : place libre, invisible s'il repart", (nv._OUVERTE["tache"], invisible(b)), (None, True))

    c = agent(3, casse=True)
    t, erreur = await montrer(c, "ouvrir")
    verifier("la fenêtre ne s'ouvre pas : dit, et place libre", (erreur, "compte rendu" in t, nv._OUVERTE["tache"], invisible(c)),
             (True, True, None, True))

    fichier = a.reglage_nav
    nv.jeter(a)
    verifier("à la fin : le fichier s'en va", (fichier.exists(), a.reglage_nav), (False, None))

    # --- Son fichier de réglages peut nommer un programme à lancer : fermé aux commandes de l'agent
    d = agent(4)
    cible = outils._TEMP / "ailleurs.json"
    cible.write_text("intact")
    d.reglage_nav.unlink()
    d.reglage_nav.symlink_to(cible)
    nv.rendre(d)
    verifier("un lien à la place du fichier : remplacé, jamais suivi", (cible.read_text(), d.reglage_nav.is_symlink(), invisible(d)),
             ("intact", False, True))
    d.reglage_nav.with_suffix(".tmp").mkdir()   # la réécriture échoue
    fichier = d.reglage_nav
    nv.rendre(d)
    verifier("réécriture ratée : plus de fichier, il repartira sans", (d.reglage_nav, fichier.exists()), (None, False))
    vrai = VRAI_DOSSIER.resolve()
    verifier("la cage ferme son dossier, et espace/ ne se renomme pas",
             (f'(subpath "{vrai}")' in permissions._cage_profil(), f'(literal "{vrai.parent}")' in permissions._cage_profil()),
             (True, True))
    verifier("Write et Edit : c'est « ce qui se lance plus tard »", permissions.ecrit_ce_qui_se_lance(
             "Write", {"file_path": str(vrai / "1-1.json")}), True)

    # --- Ce que reçoit l'agent
    taches = fond.Taches.__new__(fond.Taches)
    o = taches._options(b)
    args = o.mcp_servers[outils.NOM_NAVIGATEUR]["args"]
    verifier("options : le fichier de réglages à la place de --headless", (str(b.reglage_nav) in args, "--headless" in args),
             (True, False))
    verifier("consignes : montrer le CAPTCHA, jamais le résoudre", ("montrer_mon_navigateur" in o.system_prompt,
             "jamais toi" in o.system_prompt, "{captcha_fond}" in o.system_prompt), (True, True, False))
    sans = taches._options(fond.Tache(9, "t", datetime.now()))
    verifier("sans fenêtre possible : comme avant", ("montrer_mon_navigateur" in sans.system_prompt,
             "ne peut pas le faire" in sans.system_prompt,
             "--headless" in sans.mcp_servers[outils.NOM_NAVIGATEUR]["args"]), (False, True, True))

asyncio.run(scenario())
verifier("consignes : plus de trou à remplir chez Steve", "{captcha_fond}" in brain._consignes(ecran=False), False)
verifier("son outil n'est pas une lecture du dehors", lit_dehors("mcp__jervis__" + nv.NOM), False)
verifier("description : jamais un mot de passe", "mot de passe" in nv.outils_de(agent(5))[0].description, True)

print(f"\n{'✅' if not echecs else '❌'} navigateur visible : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
