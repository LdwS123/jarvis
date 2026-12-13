"""Le chat écrit : tu lui tapes une demande sur le tableau de bord, il te répond par écrit, sans un mot à voix haute.

La page (son propre fil, celui du serveur) dépose tes messages ici ; la boucle de Steve (asyncio) les prend un
par un. Les deux côtés se parlent à travers un verrou et `call_soon_threadsafe` : jamais d'asyncio touché
depuis le fil du serveur. Rien ne sort du Mac : la page et le serveur sont sur 127.0.0.1.

Chaque message porte un numéro `n` et la version `v` de sa dernière modification : la page demande
« ce qui a changé depuis la version V » et met à jour ses bulles (une réponse qui s'écrit mot à mot change
plusieurs fois de version).
"""

from __future__ import annotations

import asyncio
import threading
import time
from collections import deque
from typing import Any, Callable

from . import config

# Écrit dans le journal par « ＋ Nouveau » : le tableau de bord vide sa colonne à partir de là (tableau.lire_journal).
NOUVELLE_CONVERSATION = "🆕 Nouvelle conversation (il garde sa mémoire et le fil de la précédente)"
TEXTE_MAX = 4000          # au-delà, ce n'est plus une demande tapée (un fichier collé par erreur…)


class Messagerie:
    def __init__(self, garder: int = 200) -> None:
        self._verrou = threading.Lock()
        self._messages: deque[dict[str, Any]] = deque(maxlen=garder)
        self._n = 0
        self._v = 0
        self._boucle: asyncio.AbstractEventLoop | None = None
        self._arrivees: asyncio.Queue[tuple[int, str, str]] | None = None  # (n, texte, d'où : « écrit », « téléphone »)
        self._questions: dict[int, asyncio.Future] = {}
        # Appelé dans la boucle de Steve dès qu'un message arrive, avant la file : un « stop » tapé le fait taire
        # tout de suite, même s'il est en train de parler ou de finir autre chose. Faux = le message s'arrête là.
        self.urgence: Callable[[str], bool] | None = None
        # « ＋ Nouveau » : une conversation neuve qui garde sa mémoire (Cerveau.nouvelle_conversation, une coroutine).
        self.nouvelle_conversation: Callable[[], Any] | None = None
        self._fond: set[asyncio.Future] = set()  # gardées ici le temps qu'elles tournent
        # « ＋ Précise » : glisse ton message dans ce qu'il fait déjà. Appelé dans sa boucle avec (texte, origine,
        # lu, sinon) ; faux s'il ne travaille pas (le message prend alors la file, comme d'habitude). `lu` : Claude
        # l'a lu ; `sinon` : il a fini avant de le lire, le message repart dans la file.
        self.precision: Callable[[str, str, Callable[[], None], Callable[[], None]], bool] | None = None
        # « ⚡ En parallèle » : confié à un agent de fond pendant qu'il continue. Rend la phrase à afficher.
        self.parallele: Callable[[str, str], str] | None = None
        self._devant: deque[tuple[int, str, str]] = deque()  # « ↻ Plutôt ça » : passe avant ceux qui attendent

    # --- côté Steve (la boucle asyncio) ---------------------------------------------------------------

    def brancher(self, boucle: asyncio.AbstractEventLoop) -> None:
        """Steve est prêt à lire : à partir de là, la page peut écrire."""
        with self._verrou:
            self._boucle = boucle
            self._arrivees = asyncio.Queue()

    def debrancher(self) -> None:
        with self._verrou:
            self._boucle, self._arrivees = None, None
            questions, self._questions = self._questions, {}
        for futur in questions.values():  # une question en suspens vaut un non
            if not futur.done():
                futur.get_loop().call_soon_threadsafe(lambda f=futur: f.done() or f.set_result(False))

    async def prochain(self) -> str:
        """Le prochain message que tu as tapé (attend s'il n'y en a pas). La page le voit « pris en main »."""
        return (await self.prochain_avec_origine())[0]

    async def prochain_avec_origine(self) -> tuple[str, str]:
        """Le prochain message, et d'où il vient : « écrit » (le chat du Mac) ou « téléphone » (tapé ou dit depuis
        ton téléphone : tu n'es pas devant le Mac, le gardien le sait)."""
        assert self._arrivees is not None, "appelle brancher() d'abord"
        while True:
            if self._devant:
                n, texte, origine = self._devant.popleft()
            elif (arrivee := await self._arrivees.get()) is None:
                continue  # (le réveil d'un « plutôt ça », déjà pris)
            else:
                n, texte, origine = arrivee
            self.fermer(n)
            return texte, origine

    def ajouter(self, qui: str, texte: str = "", fini: bool = True, **en_plus: Any) -> int:
        """Une nouvelle bulle (« toi », « steve », « question », « info »). Renvoie son numéro. `en_plus` : ce que
        la page montre en plus (« dit » : tu l'as dit dans ton téléphone)."""
        with self._verrou:
            self._n += 1
            self._v += 1
            self._messages.append({"n": self._n, "v": self._v, "qui": qui, "texte": texte, "fini": fini,
                                   "quand": time.strftime("%H:%M"), "reponse": None, **en_plus})
            return self._n

    def _modifier(self, n: int, **champs: Any) -> None:
        with self._verrou:
            for m in reversed(self._messages):
                if m["n"] == n:
                    self._v += 1
                    m.update(champs, v=self._v)
                    return

    def completer(self, n: int, morceau: str) -> None:
        """La réponse qui s'écrit : un morceau de plus au bout de la bulle."""
        with self._verrou:
            for m in reversed(self._messages):
                if m["n"] == n:
                    self._v += 1
                    m["texte"] += morceau
                    m["v"] = self._v
                    return

    def fermer(self, n: int, texte: str | None = None) -> None:
        """La réponse est finie (et `texte` la remplace si on le donne : la version propre)."""
        self._modifier(n, fini=True, **({"texte": texte} if texte is not None else {}))

    async def demander(self, question: str, delai: float = config.QUESTION_FOND_S) -> bool:
        """Une question oui/non dans le chat (boutons Oui / Non). Pas de réponse à temps = non."""
        n = self.ajouter("question", question, fini=False)
        futur = asyncio.get_running_loop().create_future()
        with self._verrou:
            self._questions[n] = futur
        try:
            return await asyncio.wait_for(asyncio.shield(futur), delai)
        except asyncio.TimeoutError:
            return False
        finally:
            with self._verrou:
                self._questions.pop(n, None)
            reponse = futur.result() if futur.done() and not futur.cancelled() else None
            self._modifier(n, fini=True, reponse="oui" if reponse else "non")

    # --- côté page (le fil du serveur) ------------------------------------------------------------------

    def branchee(self) -> bool:
        with self._verrou:
            return self._boucle is not None

    def recevoir(self, texte: str, origine: str = "écrit", dit: bool = False) -> bool:
        """Un message tapé sur la page. Faux si Steve n'écoute pas (en train de démarrer, ou mode sans chat)."""
        return self.recevoir_numero(texte, origine, dit) > 0

    def recevoir_numero(self, texte: str, origine: str = "écrit", dit: bool = False) -> int:
        """Comme recevoir, mais rend le numéro de ta bulle (0 : pas reçu) : le téléphone lit à voix haute la
        réponse qui la suit. `dit` : tu l'as dit (le bouton pour parler), pas tapé."""
        texte = " ".join(texte.split())[:TEXTE_MAX]
        with self._verrou:
            boucle, arrivees = self._boucle, self._arrivees
        if not texte or boucle is None or arrivees is None:
            return 0
        n = self.ajouter("toi", texte, fini=False, **({"origine": origine} if origine != "écrit" else {}),
                         **({"dit": True} if dit else {}))  # pas encore lu : il finit peut-être autre chose
        boucle.call_soon_threadsafe(self._arrivee, arrivees, n, texte, origine)
        return n

    def _arrivee(self, arrivees: asyncio.Queue, n: int, texte: str, origine: str = "écrit") -> None:
        """Dans la boucle de Steve : l'urgence d'abord (un « stop »), puis la file."""
        try:
            suite = self.urgence is None or self.urgence(texte)
        except Exception:
            suite = True  # une urgence qui plante ne doit pas perdre ton message
        if not suite:
            self.fermer(n)
            self.ajouter("info", "Arrêté.")
            return
        arrivees.put_nowait((n, texte, origine))

    def recevoir_en_mode(self, texte: str, origine: str = "écrit", mode: str = "apres", dit: bool = False) -> int:
        """Ce que tu lui écris pendant qu'il fait autre chose, et comment : « apres » (la file, comme d'habitude),
        « precise » (glissé dans ce qu'il fait), « plutot » (il lâche ce qu'il fait et passe à ça), « parallele »
        (un agent de fond s'en charge). Rend le numéro de ta bulle (0 : pas reçu)."""
        if mode not in {"precise", "plutot", "parallele"}:
            return self.recevoir_numero(texte, origine, dit)
        texte = " ".join(texte.split())[:TEXTE_MAX]
        with self._verrou:
            boucle, arrivees = self._boucle, self._arrivees
        if not texte or boucle is None or arrivees is None:
            return 0
        n = self.ajouter("toi", texte, fini=False, mode=mode, **({"origine": origine} if origine != "écrit" else {}),
                         **({"dit": True} if dit else {}))
        boucle.call_soon_threadsafe(self._en_mode, arrivees, n, texte, origine, mode)
        return n

    def _en_mode(self, arrivees: asyncio.Queue, n: int, texte: str, origine: str, mode: str) -> None:
        """Dans la boucle de Steve. Un « stop » reste un stop, quel que soit le bouton."""
        try:
            if self.urgence is not None and not self.urgence(texte):
                self.fermer(n)
                self.ajouter("info", "Arrêté.")
                return
        except Exception:
            pass
        if mode == "precise" and self.precision is not None:
            try:
                if self.precision(texte, origine, lambda: self.fermer(n),
                                  lambda: arrivees.put_nowait((n, texte, origine))):
                    return
            except Exception:
                pass
        elif mode == "plutot":
            try:
                if self.urgence is not None:
                    self.urgence("stop")  # il se tait et lâche la réponse en cours…
            except Exception:
                pass
            self._devant.append((n, texte, origine))  # … et prend celle-ci avant ce qui attendait
            arrivees.put_nowait(None)
            return
        elif mode == "parallele" and self.parallele is not None:
            try:
                phrase = self.parallele(texte, origine)
            except Exception as e:
                phrase = f"Je n'ai pas pu lancer d'agent ({type(e).__name__}) : je le fais à la suite."
            else:
                self.fermer(n)
                self.ajouter("info", phrase)
                return
            self.ajouter("info", phrase)
        arrivees.put_nowait((n, texte, origine))  # pas de quoi glisser ni d'agent : la file, comme d'habitude

    def geste_fait(self, n: int) -> bool:
        """Tu as touché le bouton d'un geste sur ton téléphone (appeler, ouvrir…) : il est marqué fait."""
        m = self.message(n)
        if m is None or m.get("qui") != "geste":
            return False
        self._modifier(n, fait=True)
        return True

    def arreter(self) -> bool:
        """Le bouton STOP de la page : comme un « stop » tapé, sans bulle « toi ». Faux si Steve n'écoute pas."""
        with self._verrou:
            boucle = self._boucle
        if boucle is None:
            return False
        boucle.call_soon_threadsafe(self._stop)
        return True

    def _stop(self) -> None:
        """Dans la boucle de Steve : il se tait, lâche ce qu'il fait, et le dit dans le fil."""
        try:
            if self.urgence is not None:
                self.urgence("stop")
        except Exception:
            self.ajouter("info", "Je n'ai pas réussi à l'arrêter : redis « stop ».")
            return
        self.ajouter("info", "Arrêté.")

    def nouveau_chat(self) -> bool:
        """Le bouton « ＋ Nouveau » : une conversation neuve, sans rien oublier (s'il répond, après sa réponse).
        Faux si Steve n'écoute pas."""
        with self._verrou:
            boucle = self._boucle
        if boucle is None or self.nouvelle_conversation is None:
            return False
        boucle.call_soon_threadsafe(self._neuf)
        self.ajouter("info", "Nouvelle conversation. Je garde ma mémoire et le fil de la précédente : "
                             "demande-moi la suite quand tu veux.")
        return True

    def _neuf(self) -> None:
        """Dans la boucle de Steve."""
        if self.nouvelle_conversation is not None:
            tache = asyncio.ensure_future(self.nouvelle_conversation())
            self._fond.add(tache)
            tache.add_done_callback(self._fond.discard)

    def repondre(self, n: int, oui: bool) -> bool:
        """Un clic sur Oui ou Non. Faux si la question n'attend plus."""
        with self._verrou:
            futur = self._questions.get(n)
        if futur is None or futur.done():
            return False
        futur.get_loop().call_soon_threadsafe(lambda: futur.done() or futur.set_result(oui))
        return True

    def message(self, n: int) -> dict[str, Any] | None:
        """Une bulle par son numéro (une copie), ou None si elle n'est plus là."""
        with self._verrou:
            return next((dict(m) for m in reversed(self._messages) if m["n"] == n), None)

    def executer(self, travail: Any, delai: float) -> Any:
        """Depuis le fil du serveur : fait tourner `travail` (une coroutine) dans la boucle de Steve et attend son
        résultat. None si Steve n'écoute pas, ou si c'est trop long ou que ça plante."""
        with self._verrou:
            boucle = self._boucle
        if boucle is None:
            travail.close()
            return None
        futur = asyncio.run_coroutine_threadsafe(travail, boucle)
        try:
            return futur.result(delai)
        except Exception:
            futur.cancel()
            return None

    def depuis(self, v: int) -> dict[str, Any]:
        """Ce qui a changé depuis la version `v` (tout, si v vaut 0), et la version actuelle."""
        with self._verrou:
            return {"v": self._v, "branche": self._boucle is not None,
                    "messages": [dict(m) for m in self._messages if m["v"] > v]}


MESSAGERIE = Messagerie()
