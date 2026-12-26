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
et la session de l'agent sait redémarrer un seul de ses serveurs sans perdre le fil. Ce qui se perd : ce qui était
tapé dans la page, et les cookies qui meurent avec la fenêtre ; l'outil dit à l'agent de rouvrir la page.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import time
from pathlib import Path
from typing import Any, Callable

from claude_agent_sdk import tool

from . import attente, config, outils

NOM = "montrer_mon_navigateur"
CALME_MAX_S = 60   # tu tapes sans arrêt : au bout d'une minute, la fenêtre s'ouvre quand même
_OUVERTE: dict[str, Any] = {"tache": None}   # l'agent dont la fenêtre est ouverte, un seul à la fois


# --- Le fichier de réglages de son navigateur -------------------------------------------------------------------
def _ecrire(fichier: Path, invisible: bool) -> None:
    fichier.write_text(json.dumps({"browser": {"launchOptions": {"headless": invisible}}}), encoding="utf-8")


def preparer(numero: int) -> Path | None:
    """Le fichier de réglages du navigateur d'un agent, invisible au départ. None : pas de bascule, tout le reste marche."""
    fichier = outils._TEMP / f"navigateur-{numero}.json"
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
        with contextlib.suppress(OSError):
            _ecrire(tache.reglage_nav, True)


def jeter(tache: Any) -> None:
    """La tâche est finie pour de bon : son fichier de réglages s'en va."""
    if tache.reglage_nav is not None:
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


def _lire_vraie(pid: int) -> list[tuple[str, str, str, int | None]] | None:
    from . import ax
    try:
        return ax.page_de(pid, sinon_premiere=True)
    except Exception:
        return None


def _devant_vrai(pid: int) -> bool:
    from . import ax
    try:
        app = ax.application(pid) if ax.autorise() else None
        return bool(app is not None and app.mettre("AXFrontmost", True))
    except Exception:
        return False

LIRE: Callable[[int], list[tuple[str, str, str, int | None]] | None] = _lire_vraie   # remplaçables dans les tests
DEVANT: Callable[[int], bool] = _devant_vrai


async def _passer_devant(tache: Any) -> bool:
    pid = await _pid(tache)
    return pid is not None and await asyncio.to_thread(DEVANT, pid)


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
    attente.DEVANT[cle] = lambda: _passer_devant(tache)
    try:
        return await _guetter(tache, site, cle, premiere)
    finally:   # finie ou coupée : plus rien ne t'attend ; à rappeler : elle reste dans la liste un moment
        if cle in attente._DEBUTS:
            attente._ACTIFS[cle] = ("captcha", site, time.monotonic() + attente.SUITE_S)
        else:
            attente._ACTIFS.pop(cle, None)
            attente.DEVANT.pop(cle, None)


async def _guetter(tache: Any, site: str, cle: str, premiere: bool) -> dict[str, Any]:
    if premiere:
        if await _calme() and not await attente.absent():
            await _passer_devant(tache)
        ou = await attente.prevenir(f"Un CAPTCHA t'attend sur {site}, dans la fenêtre de navigateur d'un de mes agents. "
                                    "Fais-le, il reprend tout seul. Rien d'autre à y taper.", cle)
    else:
        ou = "il est déjà prévenu"
    vu: dict[str, Any] = {"pid": False, "page": False, "captcha": False, "titre": "", "raison": ""}

    async def fait() -> bool:
        pid = await _pid(tache)
        if pid is None:
            vu["raison"] = "La fenêtre s'est fermée" if vu["pid"] else ""
            return bool(vu["pid"])
        vu["pid"] = True
        elements = await asyncio.to_thread(LIRE, pid)
        if not elements:   # la page charge, ou macOS ne la laisse pas lire
            return False
        vu["page"] = True
        titre = next((t for role, _s, t, _v in elements if role == "AXWebArea"), "")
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
