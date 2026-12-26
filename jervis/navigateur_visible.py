"""Un CAPTCHA dans le navigateur invisible d'un agent de fond : la fenêtre s'ouvre, tu le fais, l'agent repart.

Un agent de fond a son navigateur à lui, sans fenêtre : un CAPTCHA qui s'y affichait l'arrêtait net, tu ne pouvais ni
le voir ni le faire. Son outil montrer_mon_navigateur, en trois étapes :
  - « ouvrir » : son navigateur redémarre avec une fenêtre (une seconde environ), avec ses cookies. Il attend que tu
    lâches le clavier quelques secondes, et une seule fenêtre d'agent est ouverte à la fois : les autres patientent.
  - « attendre » : tu es prévenu (notification, et ton iPhone si tu n'es pas là), la fenêtre passe devant. C'est le code du Mac
    qui guette la page, comme pour ton navigateur (attente.py) : dès que c'est passé, l'agent reprend tout seul.
  - « refermer » : son navigateur redevient invisible. Fait d'office si l'agent finit, échoue ou est annulé.

Rien ici ne résout un CAPTCHA ni ne le contourne : c'est toi qui le fais, dans la fenêtre. Et rien que ça : un mot de
passe tapé là serait lisible par l'agent, l'outil ne sert donc jamais à te faire te connecter.

Ce qui rend la bascule possible : le navigateur lit un petit fichier de réglages à son démarrage (invisible ou non),
et la session de l'agent sait redémarrer un seul de ses serveurs sans perdre le fil. Ce fichier pourrait aussi nommer
le programme à lancer : il vit donc dans espace/navigateurs/, fermé en écriture aux commandes de l'agent (la cage,
permissions.py), et le code le réécrit avant chaque bascule. Ce qui se perd : ce qui était
tapé dans la page, et les cookies qui meurent avec la fenêtre ; l'outil dit à l'agent de rouvrir la page.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import time
from pathlib import Path
from typing import Any, Callable

from claude_agent_sdk import tool

from . import attente, config, outils
from .comptes import hote

NOM = "montrer_mon_navigateur"
DOSSIER = config.DOSSIER / "espace" / "navigateurs"   # le même que dans permissions._STEVE_DOSSIERS
REGARD_S = 4       # avant de te prévenir : le temps de lire l'adresse de la page
CALME_MAX_S = 60   # tu tapes sans arrêt : au bout d'une minute, la fenêtre s'ouvre quand même
_OUVERTE: dict[str, Any] = {"tache": None}   # l'agent dont la fenêtre est ouverte, un seul à la fois


# --- Le fichier de réglages de son navigateur -------------------------------------------------------------------
def _ecrire(fichier: Path, invisible: bool) -> None:
    """D'un bloc : jamais un fichier à moitié écrit, ni à travers un lien posé à sa place."""
    fichier.parent.mkdir(parents=True, exist_ok=True)
    neuf = fichier.with_suffix(".tmp")
    neuf.unlink(missing_ok=True)
    with os.fdopen(os.open(neuf, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump({"browser": {"launchOptions": {"headless": invisible}}}, f)
    os.replace(neuf, fichier)


def preparer(numero: int) -> Path | None:
    """Le fichier de réglages du navigateur d'un agent, invisible au départ. None : pas de bascule, tout le reste marche."""
    fichier = DOSSIER / f"{os.getpid()}-{numero}.json"
    try:
        _ecrire(fichier, True)
    except OSError:
        return None
    return fichier


def rendre(tache: Any) -> None:
    """L'agent s'arrête (fini, coupé, annulé) : la place est libre, plus rien ne t'attend chez lui, et s'il repart,
    son navigateur est de nouveau invisible."""
    if _OUVERTE["tache"] is tache:
        _OUVERTE["tache"] = None
    _oublier(tache)
    if tache.reglage_nav is not None:
        try:
            _ecrire(tache.reglage_nav, True)
        except OSError:   # pas sûr de ce qu'il dit : s'il repart, ce sera sans lui, invisible comme avant
            jeter(tache)


def jeter(tache: Any) -> None:
    """La tâche est finie pour de bon : son fichier de réglages s'en va."""
    if tache.reglage_nav is not None:
        with contextlib.suppress(OSError):
            tache.reglage_nav.unlink(missing_ok=True)
        tache.reglage_nav = None


def _prefixe(tache: Any) -> str:
    return f"agent-{tache.numero}-"


def _oublier(tache: Any) -> None:
    for registre in (attente._ACTIFS, attente._DEBUTS, attente.DEVANT):
        for cle in [c for c in registre if c.startswith(_prefixe(tache))]:
            registre.pop(cle, None)


# --- Sa fenêtre : la trouver, la lire, la mettre devant ---------------------------------------------------------
def pid_dans(sortie: str, profil: Path) -> int | None:
    """Le navigateur lancé sur ce profil, dans la liste des programmes : ni ses programmes d'à côté (--type=…), ni
    celui d'un autre agent (profil-fond-1 n'est pas profil-fond-12)."""
    marque = f"--user-data-dir={profil}"
    for ligne in sortie.splitlines():
        pid, _, commande = ligne.strip().partition(" ")
        _, trouve, suite = commande.partition(marque)
        if trouve and suite[:1] in ("", " ") and " --type=" not in commande and pid.isdigit():
            return int(pid)
    return None


async def _pid(tache: Any) -> int | None:
    if tache.profil is None:
        return None
    code, sortie = await attente.LANCER("/bin/ps", "-axww", "-o", "pid=,command=")
    return None if code else pid_dans(sortie.decode("utf-8", "replace"), tache.profil)


Lue = tuple[str | None, list[tuple[str, str, str, int | None]]]   # l'adresse de la page, et ce qu'elle montre


def _lire_vraie(pid: int) -> Lue | None:
    from . import ax
    try:
        return ax.page_et_adresse(pid)
    except Exception:
        return None


def _devant_vrai(pid: int) -> bool:
    from . import ax
    try:
        app = ax.application(pid) if ax.autorise() else None
        return bool(app is not None and app.mettre("AXFrontmost", True))
    except Exception:
        return False

LIRE: Callable[[int], Lue | None] = _lire_vraie   # remplaçables dans les tests
DEVANT: Callable[[int], bool] = _devant_vrai


async def _lire(tache: Any) -> Lue | None:
    pid = await _pid(tache)
    lue = await asyncio.to_thread(LIRE, pid) if pid is not None else None
    return lue if lue and lue[1] else None


def _ailleurs(lue: Lue | None, site: str) -> str:
    """La page n'est pas sur le site que l'agent annonce : ce qu'elle montre vraiment. "" : c'est bien lui, ou illisible."""
    if lue is None or lue[0] is None or attente._du_site(lue[0], site):
        return ""
    return hote(lue[0]) or "une page vide"


async def _passer_devant(tache: Any, site: str) -> bool:
    """Sa fenêtre devant, seulement si elle montre bien le site annoncé, ou si macOS ne laisse pas lire laquelle."""
    pid = await _pid(tache)
    return pid is not None and not _ailleurs(await _lire(tache), site) and await asyncio.to_thread(DEVANT, pid)


async def _calme() -> bool:
    inactif = await attente.inactif_depuis()
    return inactif is None or inactif >= attente.CALME_S


# --- Les trois étapes -------------------------------------------------------------------------------------------
async def _basculer(tache: Any, invisible: bool) -> bool:
    """Son navigateur redémarre, avec ou sans fenêtre. Faux : il n'a pas voulu."""
    if tache.client is None or tache.reglage_nav is None:
        return False
    try:
        _ecrire(tache.reglage_nav, invisible)
        await tache.client.reconnect_mcp_server(outils.NOM_NAVIGATEUR)
        return True
    except Exception:
        return False


async def _ouvrir(tache: Any, site: str) -> dict[str, Any]:
    if _OUVERTE["tache"] is tache:
        return attente._texte("Ta fenêtre est déjà ouverte : va sur la page avec browser_navigate, puis etape = « attendre ».")

    async def libre() -> bool:
        return _OUVERTE["tache"] is None
    if not await attente._jusqu_a(libre, config.ATTENTE_MAX_S) or _OUVERTE["tache"] is not None:
        return attente._texte("Un autre de tes collègues a déjà sa fenêtre ouverte, et l'utilisateur ne fait qu'un "
                              "CAPTCHA à la fois : avance sur le reste, puis rappelle avec etape = « ouvrir ».")
    _OUVERTE["tache"] = tache
    ouverte = False
    try:
        await attente._jusqu_a(_calme, CALME_MAX_S)
        ouverte = await _basculer(tache, invisible=False)
    finally:   # ratée, ou coupée en route : la place se libère
        if not ouverte:
            _OUVERTE["tache"] = None
    if not ouverte:
        await _basculer(tache, invisible=True)
        return attente._erreur("La fenêtre ne s'est pas ouverte. Arrête ce chemin-là et dis dans ton compte rendu "
                               f"qu'un CAPTCHA attend l'utilisateur sur {site}.")
    return attente._texte(
        "Ton navigateur a maintenant une fenêtre, vide : retourne sur la page avec browser_navigate (tes cookies sont "
        "là ; ce qui était tapé est perdu, remplis-le de nouveau) jusqu'à revoir le CAPTCHA. N'y touche pas, puis "
        f"rappelle avec etape = « attendre », site = « {site} ». S'il n'est plus là, continue normalement.")


async def _attendre(tache: Any, site: str) -> dict[str, Any]:
    if _OUVERTE["tache"] is not tache:
        return attente._erreur("Ta fenêtre n'est pas ouverte : commence par etape = « ouvrir ».")
    cle, maintenant = f"{_prefixe(tache)}{site}", time.monotonic()
    premiere = maintenant - attente._DEBUTS.get(cle, -1e9) >= config.ATTENTE_GESTE_TOTAL_S
    if premiere:
        attente._DEBUTS[cle] = maintenant
    attente._ACTIFS[cle] = ("captcha", site, float("inf"))
    attente.DEVANT[cle] = lambda: _passer_devant(tache, site)
    try:
        return await _guetter(tache, site, cle, premiere)
    finally:   # finie ou coupée : plus rien ne t'attend ; à rappeler : elle reste dans la liste un moment
        if cle in attente._DEBUTS:
            attente._ACTIFS[cle] = ("captcha", site, time.monotonic() + attente.SUITE_S)
        else:
            attente._ACTIFS.pop(cle, None)
            attente.DEVANT.pop(cle, None)


def _titre(elements: list[tuple[str, str, str, int | None]]) -> str:
    return next((t for role, _s, t, _v in elements if role == "AXWebArea"), "")


def _pas_la(ailleurs: str, site: str) -> dict[str, Any]:
    return attente._erreur(f"Ta fenêtre montre {ailleurs}, pas {site} : l'utilisateur n'y fera rien. Si le CAPTCHA est "
                           "passé, continue. Sinon retourne sur la bonne page avec browser_navigate, ou rappelle avec "
                           "le vrai domaine dans `site`.")


async def _guetter(tache: Any, site: str, cle: str, premiere: bool) -> dict[str, Any]:
    vu: dict[str, Any] = {"pid": False, "page": False, "captcha": False, "titre": "", "raison": "",
                          "ailleurs": ""}
    if premiere:
        # C'est l'agent qui dit où il est, et une page peut l'avoir trompé : l'adresse se lit dans la fenêtre elle-même,
        # avant de te la mettre sous les yeux.
        lue: Lue | None = None

        async def lisible() -> bool:
            nonlocal lue
            lue = await _lire(tache)
            return lue is not None and not _ailleurs(lue, site)
        await attente._jusqu_a(lisible, REGARD_S)
        if ailleurs := _ailleurs(lue, site):
            attente._DEBUTS.pop(cle, None)
            return _pas_la(ailleurs, site)
        sure = lue is not None and lue[0] is not None
        if sure:   # ce regard compte : un CAPTCHA fait aussitôt se voit à sa disparition
            vu.update(pid=True, page=True, captcha=attente.etat_page(lue[1])["captcha"], titre=_titre(lue[1]))
        if vu["captcha"] and await _calme() and not await attente.absent():
            await _passer_devant(tache, site)
        ou = await attente.prevenir(
            f"Un CAPTCHA t'attend sur {site}, dans la fenêtre de navigateur d'un de mes agents. Fais-le, il reprend tout "
            "seul. Rien d'autre à y taper." if sure else
            f"Un de mes agents dit qu'un CAPTCHA t'attend sur {site}, dans sa fenêtre de navigateur. Je n'ai pas pu lire "
            "l'adresse : regarde-la avant de le faire, et ne tape rien d'autre.", cle)
    else:
        ou = "il est déjà prévenu"

    async def fait() -> bool:
        pid = await _pid(tache)
        if pid is None:
            vu["raison"] = "La fenêtre s'est fermée" if vu["pid"] else ""
            return bool(vu["pid"])
        vu["pid"] = True
        lue = await asyncio.to_thread(LIRE, pid)
        if not lue or not lue[1]:   # la page charge, ou macOS ne la laisse pas lire
            return False
        if not vu["page"] and (ailleurs := _ailleurs(lue, site)):   # jamais vu sur ce site : ce n'est pas « la suite »
            vu["ailleurs"] = ailleurs
            return True
        elements = lue[1]
        vu["page"] = True
        titre = _titre(elements)
        etat = attente.etat_page(elements)
        if etat["passe"]:
            vu["raison"] = "Le CAPTCHA est passé"
        elif vu["captcha"] and not etat["captcha"]:
            vu["raison"] = "Le CAPTCHA est parti"
        elif vu["titre"] and titre and attente._COMPTEUR.sub("", titre) != attente._COMPTEUR.sub("", vu["titre"]):
            vu["raison"] = "La page est passée à la suite"
        vu["captcha"] = vu["captcha"] or etat["captcha"]
        vu["titre"] = vu["titre"] or titre
        return bool(vu["raison"])

    # D'abord le temps d'un geste. S'il n'a rien pu lire d'ici là (pas de profil à lui, pas d'Accessibilité), inutile
    # de guetter plus longtemps : l'agent regarde la page lui-même. Sauf Mac verrouillé : macOS cache alors toutes les
    # fenêtres, et tu ne peux rien faire non plus ; autant attendre ton retour ici, sans réveiller l'agent.
    fini = await attente._jusqu_a(fait, config.ATTENTE_TELEPHONE_S)
    verrouille = not fini and not vu["page"] and await attente.ecran_verrouille()
    if not fini and (vu["page"] or verrouille):
        fini = await attente._jusqu_a(fait, max(config.ATTENTE_MAX_S - config.ATTENTE_TELEPHONE_S, 0))
    if vu["ailleurs"]:
        attente._DEBUTS.pop(cle, None)
        return _pas_la(vu["ailleurs"], site)
    if fini:
        attente._DEBUTS.pop(cle, None)
        return attente._texte(f"({ou}) {vu['raison']} : c'est fait de son côté. Vérifie avec browser_snapshot, finis ce "
                              "que tu faisais sur ce site, puis etape = « refermer ». Encore bloqué ? Rappelle avec "
                              "etape = « attendre ».")
    constat = ("Rien n'a encore bougé." if vu["page"] else "Le Mac est verrouillé, l'utilisateur n'est pas devant." if verrouille
               else "Le Mac ne peut pas lire ta fenêtre : regarde avec browser_snapshot.")
    if time.monotonic() - attente._DEBUTS.get(cle, 0) < config.ATTENTE_GESTE_TOTAL_S:
        return attente._texte(f"({ou}) {constat} Si le CAPTCHA est encore là, rappelle tout de suite avec etape = « attendre », "
                              "sans y toucher ; s'il est passé, continue.")
    attente._DEBUTS.pop(cle, None)
    return attente._texte(f"({ou}) {constat} Ça fait {config.ATTENTE_GESTE_TOTAL_S / 60:.0f} min : etape = « refermer », "
                          f"fais le reste, et dis dans ton compte rendu qu'un CAPTCHA l'attend sur {site}. Ne le "
                          "contourne pas.")


async def _refermer(tache: Any) -> dict[str, Any]:
    if _OUVERTE["tache"] is not tache:
        return attente._texte("Ta fenêtre n'est pas ouverte : rien à refermer.")
    _oublier(tache)
    try:
        refermee = await _basculer(tache, invisible=True)
    finally:
        _OUVERTE["tache"] = None
    if not refermee:
        return attente._erreur("La fenêtre ne s'est pas refermée : appelle browser_close.")
    return attente._texte("Ton navigateur est de nouveau invisible, et vide : browser_navigate pour continuer (tes cookies sont là).")


def outils_de(tache: Any) -> list[Any]:
    """L'outil d'un agent, attaché à SON navigateur (chaque agent a le sien)."""
    @tool(NOM, "Un CAPTCHA (ou « vérifiez que vous êtes humain ») bloque TON navigateur invisible : montre-le à "
          "l'utilisateur, qui le fait lui-même. `etape` : « ouvrir » (ton navigateur redémarre avec une fenêtre ; retourne "
          "sur la page avec browser_navigate), puis « attendre » (il est prévenu, et tu reprends dès que c'est fait), "
          "puis « refermer » quand tu as fini sur ce site. `site` = le domaine (« reddit.com »). Tu ne cliques ni ne "
          "résous jamais le CAPTCHA, par aucun moyen. Pas pour un mot de passe : il ne doit rien taper d'autre là.",
          {"type": "object",
           "properties": {"etape": {"type": "string", "enum": ["ouvrir", "attendre", "refermer"]},
                          "site": {"type": "string"}},
           "required": ["etape"]})
    async def montrer_mon_navigateur(args: dict[str, Any]) -> dict[str, Any]:
        etape = str(args.get("etape") or "").strip().lower()
        if etape == "refermer":
            return await _refermer(tache)
        if etape not in ("ouvrir", "attendre"):
            return attente._erreur("`etape` = « ouvrir », « attendre » ou « refermer ».")
        if (site := attente._site(args.get("site"))) is None:
            return attente._erreur("`site` = le domaine de la page qui montre le CAPTCHA (« reddit.com »).")
        return await (_ouvrir if etape == "ouvrir" else _attendre)(tache, site)

    return [montrer_mon_navigateur]
