"""Steve depuis ton téléphone, et ce que tu lui dis pendant qu'il travaille : les quatre façons d'écrire
(＋ Précise, ↻ Plutôt ça, ⚡ En parallèle, Après), « Lui dire… » sur un agent, les boutons qu'il pose sur ton
téléphone (sur_le_telephone), ce que tu lui envoies (photos, fichiers, ta position), et ses consignes d'agents.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_mobile.py

Sans Claude, ni réseau, ni port : de faux rappels jouent Steve, et tous les fichiers vont dans un dossier
temporaire (jamais ton vrai dossier perso ni ton espace).
"""

import asyncio
import os
import re
import tempfile
import threading
from datetime import datetime
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import brain, chat, config, fond, outils, poche, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}", flush=True)


def refuse(nom: str, travail) -> None:
    """Le travail doit lever ValueError (un refus expliqué)."""
    try:
        travail()
    except ValueError:
        verifier(nom, True, True)
    else:
        verifier(nom, "accepté", "refusé")


TMP = Path(tempfile.mkdtemp(prefix="jervis-test-mobile-")).resolve()


# --- 1. Les quatre façons d'écrire pendant qu'il travaille ---------------------------------------------------------

async def modes() -> None:
    m = chat.Messagerie()
    verifier("pas branché : rien de reçu", m.recevoir_en_mode("salut", mode="precise"), 0)
    m.brancher(asyncio.get_running_loop())

    async def suivant() -> tuple[str, str]:
        return await asyncio.wait_for(m.prochain_avec_origine(), 2)

    async def laisser_passer() -> None:
        for _ in range(3):
            await asyncio.sleep(0)

    # Après : la file, comme d'habitude (et un mode inconnu fait pareil).
    m.recevoir_en_mode("un", mode="apres")
    verifier("après : la file", await suivant(), ("un", "écrit"))
    m.recevoir_en_mode("deux", "téléphone", mode="n'importe quoi")
    verifier("mode inconnu : la file", await suivant(), ("deux", "téléphone"))

    # ＋ Précise : glissé dans ce qu'il fait, sans passer par la file.
    glisses: list[tuple[str, str]] = []

    def precision(texte, origine, lu, _sinon):
        glisses.append((texte, origine))
        lu()
        return True
    m.precision = precision
    n = m.recevoir_en_mode("  ajoute   le prix ", "téléphone", "precise")
    await laisser_passer()
    verifier("précise : glissé tel quel (espaces nettoyés)", glisses, [("ajoute le prix", "téléphone")])
    bulle = m.message(n)
    verifier("précise : sa bulle est lue et marquée", (bulle["fini"], bulle["mode"], bulle["origine"]),
             (True, "precise", "téléphone"))
    verifier("précise : rien dans la file", m._arrivees.qsize(), 0)

    m.precision = lambda *_a: False   # il ne fait rien en ce moment
    m.recevoir_en_mode("trois", mode="precise")
    verifier("précise mais il ne travaille pas : la file", await suivant(), ("trois", "écrit"))

    m.precision = lambda _t, _o, _lu, sinon: (sinon(), True)[1]   # il a fini avant de le lire
    m.recevoir_en_mode("quatre", mode="precise")
    verifier("précise lue trop tard : devient la demande suivante", await suivant(), ("quatre", "écrit"))

    def plante(*_a):
        raise RuntimeError("boum")
    m.precision = plante
    m.recevoir_en_mode("cinq", mode="precise")
    verifier("précise qui plante : le message n'est pas perdu", await suivant(), ("cinq", "écrit"))

    # Un « stop » reste un stop, quel que soit le bouton.
    m.precision = precision
    m.urgence = lambda texte: texte.lower() != "stop"
    n = m.recevoir_en_mode("stop", mode="precise")
    await laisser_passer()
    infos = [x["texte"] for x in m.depuis(0)["messages"] if x["qui"] == "info"]
    verifier("stop en mode précise : arrêté", (m.message(n)["fini"], infos[-1:]), (True, ["Arrêté."]))
    verifier("stop en mode précise : rien glissé", len(glisses), 1)

    # ↻ Plutôt ça : il lâche ce qu'il fait, et ce message passe devant ceux qui attendaient.
    urgences: list[str] = []
    m.urgence = lambda texte: (urgences.append(texte), True)[1]
    m.recevoir_en_mode("vieux", mode="apres")
    m.recevoir_en_mode("nouveau", mode="plutot")
    await laisser_passer()
    verifier("plutôt ça : il se tait d'abord", "stop" in urgences, True)
    verifier("plutôt ça : passe devant", await suivant(), ("nouveau", "écrit"))
    verifier("plutôt ça : l'ancien suit", await suivant(), ("vieux", "écrit"))
    m.recevoir_en_mode("après le réveil", mode="apres")
    verifier("le réveil vide de « plutôt ça » est sauté", await suivant(), ("après le réveil", "écrit"))
    m.urgence = None

    # ⚡ En parallèle : un agent de fond s'en charge, rien dans la file.
    paralleles: list[tuple[str, str]] = []
    m.parallele = lambda texte, origine: (paralleles.append((texte, origine)), "⚡ Agent 3 lancé en parallèle.")[1]
    n = m.recevoir_en_mode("compare trois mutuelles", "téléphone", "parallele")
    await laisser_passer()
    infos = [x["texte"] for x in m.depuis(0)["messages"] if x["qui"] == "info"]
    verifier("en parallèle : confié à un agent", paralleles, [("compare trois mutuelles", "téléphone")])
    verifier("en parallèle : la phrase dans le fil", infos[-1], "⚡ Agent 3 lancé en parallèle.")
    verifier("en parallèle : bulle lue, file vide", (m.message(n)["fini"], m._arrivees.qsize()), (True, 0))

    def refuse_agent(_t, _o):
        raise RuntimeError("déjà 8 agents")
    m.parallele = refuse_agent
    m.recevoir_en_mode("encore un", mode="parallele")
    verifier("en parallèle impossible : il le fait à la suite", await suivant(), ("encore un", "écrit"))
    infos = [x["texte"] for x in m.depuis(0)["messages"] if x["qui"] == "info"]
    verifier("en parallèle impossible : il le dit", infos[-1].startswith("Je n'ai pas pu lancer d'agent"), True)

    # Un geste touché sur ton téléphone.
    g = m.ajouter("geste", "Appeler Paul", genre="appeler", lien="tel:0612345678")
    verifier("geste fait", (m.geste_fait(g), m.message(g).get("fait")), (True, True))
    verifier("une bulle qui n'est pas un geste", m.geste_fait(n), False)
    verifier("un geste qui n'existe pas", m.geste_fait(9999), False)
    m.debrancher()

asyncio.run(modes())


# --- 2. ＋ Précise côté Claude : lu à la fin de l'outil en cours ---------------------------------------------------

async def precisions() -> None:
    async def rien(*_a, **_k):
        return {}
    brain.coffre.crochet = rien   # pas de coffre ici : la sortie de l'outil passe telle quelle

    async def parler(_p): ...
    async def confirmer(_q): return True
    c = brain.Cerveau(parler, confirmer, journal=lambda *_: None, patience=False)
    lus: list[str] = []
    verifier("il ne fait rien : précise refusé", c.preciser("x", "écrit", lambda: None, lambda: None), False)
    async with c._verrou:   # il répond à une demande
        verifier("il travaille : précise accepté",
                 c.preciser("prends le moins cher", "téléphone", lambda: lus.append("lu"), lambda: None), True)
        verifier("texte vide : refusé", c.preciser("   ", "écrit", lambda: None, lambda: None), False)
        entree = {"tool_name": "Read", "tool_input": {}, "tool_response": "ok"}
        sous_agent = await c._apres_outil({**entree, "agent_id": "a1"}, None, None)
        verifier("l'outil d'un sous-agent ne mange pas ta précision", (sous_agent, lus), ({}, []))
        sortie = (await c._apres_outil(entree, None, None))["hookSpecificOutput"]
        contexte = sortie.get("additionalContext", "")
        verifier("Claude lit ta précision", "« prends le moins cher »" in contexte, True)
        verifier("… en sachant qu'elle vient du téléphone", "depuis son téléphone" in contexte, True)
        verifier("… sans le {ou} du modèle", "{ou}" in contexte, False)
        verifier("ta bulle est marquée lue", lus, ["lu"])
        verifier("lue une seule fois", await c._apres_outil(entree, None, None), {})

asyncio.run(precisions())


# --- 3. « Lui dire… » et « ⚡ En parallèle » côté agents ------------------------------------------------------------

journal: list[str] = []
taches = fond.Taches(fond.Standard(), journal.append)
agent = fond.Tache(5, "Comparer trois mutuelles", datetime.now())
taches._taches[5] = agent
verifier("dire à un agent qui tourne", taches.dire(5, "  prends  aussi la MAAF ").startswith("Dit à l'agent 5"), True)
verifier("il le lira à sa prochaine étape", agent.messages, ["prends aussi la MAAF"])
verifier("un agent qui n'existe pas", taches.dire(9, "x").startswith("Pas d'agent numéro 9"), True)
verifier("rien à dire", taches.dire(5, "   "), "Rien à lui dire.")
verifier("depuis le tableau, sans la boucle de Steve : non", taches.dire_depuis_un_fil(5, "x"), False)
ronde = fond.Tache(6, "Ronde", datetime.now(), lecture_seule=True)
taches._taches[6] = ronde
verifier("sa ronde ne prend pas d'ordre", taches.dire(6, "x").startswith("C'est ta ronde"), True)
agent.fin = datetime.now()
verifier("un agent fini n'écoute plus", taches.dire(5, "trop tard"), "Rien à lui dire.")

lances: list[tuple[str, str]] = []


def faux_lancer(titre: str, brief: str) -> str:
    lances.append((titre, brief))
    taches._suivant += 1
    return f"Tâche « {titre} » lancée."
taches.lancer = faux_lancer
taches._suivant = 7
phrase = taches.lancer_en_parallele("Trouve-moi 3 devis de plombier, à Paris !", "téléphone")
verifier("en parallèle : le titre, ses premiers mots", lances[0][0], "Trouve-moi 3 devis de plombier à")
verifier("en parallèle : ton message tel quel dans son brief",
         "« Trouve-moi 3 devis de plombier, à Paris ! »" in lances[0][1], True)
verifier("en parallèle : il sait que ça vient du téléphone", "depuis son téléphone" in lances[0][1], True)
verifier("en parallèle : la phrase donne son numéro", phrase.startswith("⚡ Agent 7 lancé"), True)
taches.lancer_en_parallele("mdp : Xk9!vraiSecret puis ouvre mon espace", "écrit")
verifier("en parallèle : un mot de passe n'est ni dans le titre ni dans le brief",
         [m in " ".join(lances[-1]) for m in ("vraiSecret", "ouvre mon espace")], [False, True])
taches.lancer = lambda _t, _b: "Déjà 8 agents en cours."
try:
    taches.lancer_en_parallele("encore", "écrit")
    verifier("en parallèle refusé : une erreur", "rien", "RuntimeError")
except RuntimeError as e:
    verifier("en parallèle refusé : la raison", str(e), "Déjà 8 agents en cours.")


# --- 4. Ses consignes : des agents qui font, jamais d'audit -------------------------------------------------------

outils.lire_memoire = lambda: ""
brain.documents = lambda: ""
brain.carnet = lambda: ""
config.RACCOURCIS_TELEPHONE = ["Mode Focus", "Rentrer"]
consignes = brain._consignes(False)
verifier("aucun {…} oublié dans ses consignes", re.findall(r"\{(taches_max|raccourcis|jeton|accord_court)\}", consignes), [])
verifier("le nombre d'agents à la fois", f"{config.TACHES_MAX} agents à la fois" in consignes, True)
verifier("ses Raccourcis iOS", "Ses Raccourcis iOS : Mode Focus, Rentrer." in consignes, True)
verifier("ses agents : jamais un audit", "jamais un audit" in brain.EXPERT, True)
verifier("l'exécutant fait, il ne relit pas", "audit" in fond.EXECUTANT.prompt, True)


# --- 5. Les boutons qu'il pose sur ton téléphone ------------------------------------------------------------------

lien, domaine, garde = poche.lien_geste("appeler", "06 12 34 56 78")
verifier("appeler : un lien tel:", (lien.startswith("tel:"), garde), (True, ""))
refuse("appeler un nom : il cherche le numéro d'abord", lambda: poche.lien_geste("appeler", "Paul"))
lien, domaine, _ = poche.lien_geste("sms", "0612345678", "J'arrive")
verifier("sms : le texte encodé", lien.endswith("&body=J%27arrive"), True)
verifier("ouvrir une page https", poche.lien_geste("ouvrir", "https://www.sncf-connect.com/")[1], "www.sncf-connect.com")
for mauvais in ("javascript:alert(1)", "file:///etc/passwd", "data:text/html,x", "vbscript:x", "prefs:root=WIFI"):
    refuse(f"ouvrir refuse {mauvais.split(':')[0]}", lambda m=mauvais: poche.lien_geste("ouvrir", m))
refuse("partager un lien qui n'est pas https", lambda: poche.lien_geste("partager", "ftp://x.fr/a"))
refuse("copier sans texte", lambda: poche.lien_geste("copier"))
refuse("mail sans adresse", lambda: poche.lien_geste("mail", "paul"))
refuse("un geste inconnu", lambda: poche.lien_geste("payer", "x"))
verifier("itinéraire", poche.lien_geste("itineraire", "Gare de Lyon", "à pied")[0].startswith(
    "https://maps.apple.com/?daddr=Gare%20de%20Lyon"), True)

# Les fichiers du Mac qu'il peut t'ouvrir sur ton téléphone : dans un faux dossier perso.
maison = TMP / "maison"
for sous_dossier in ("Documents", ".ssh", "Library/Mail", "notes"):
    (maison / sous_dossier).mkdir(parents=True, exist_ok=True)
(maison / "Documents" / "devis.pdf").write_bytes(b"%PDF-1.4")
(maison / ".ssh" / "id_ed25519").write_text("secret")
(maison / "Library" / "Mail" / "boite.pdf").write_bytes(b"%PDF")
(maison / "notes" / ".env").write_text("CLE=1")
(TMP / "dehors.pdf").write_bytes(b"%PDF")
vraie_maison = Path.home
Path.home = classmethod(lambda cls: maison)
try:
    verifier("un document de ton dossier perso", poche.fichier_partageable(str(maison / "Documents" / "devis.pdf")),
             maison / "Documents" / "devis.pdf")
    refuse("pas de fichier", lambda: poche.fichier_partageable(str(maison / "rien.pdf")))
    refuse("hors de ton dossier perso", lambda: poche.fichier_partageable(str(TMP / "dehors.pdf")))
    refuse("~/.ssh", lambda: poche.fichier_partageable(str(maison / ".ssh" / "id_ed25519")))
    refuse("~/Library", lambda: poche.fichier_partageable(str(maison / "Library" / "Mail" / "boite.pdf")))
    refuse("un .env", lambda: poche.fichier_partageable(str(maison / "notes" / ".env")))
    if (maison / "LIBRARY" / "Mail" / "boite.pdf").exists():   # le disque du Mac ignore la casse
        refuse("~/LIBRARY en majuscules", lambda: poche.fichier_partageable(str(maison / "LIBRARY/Mail/boite.pdf")))
        refuse("~/.SSH en majuscules", lambda: poche.fichier_partageable(str(maison / ".SSH" / "id_ed25519")))
    max_mo = config.FICHIER_MAX_MO
    config.FICHIER_MAX_MO = 1e-6
    refuse("trop gros pour ton téléphone", lambda: poche.fichier_partageable(str(maison / "Documents" / "devis.pdf")))
    config.FICHIER_MAX_MO = max_mo
    ident = poche.partager_fichier(str(maison / "Documents" / "devis.pdf"))
    verifier("partagé sous un numéro au hasard", len(ident) >= 20, True)
    verifier("retrouvé par son numéro", poche.fichier_partage(ident), maison / "Documents" / "devis.pdf")
    verifier("un numéro inventé : rien", poche.fichier_partage("pas-un-vrai-numero"), None)
finally:
    Path.home = vraie_maison


# --- 6. Ce que ton téléphone envoie au Mac ------------------------------------------------------------------------

poche.DEPOTS = TMP / "espace" / "telephone"
photo = poche.deposer(b"\xff\xd8 photo", "IMG 0042.JPG")
verifier("rangé dans espace/telephone", photo.parent, poche.DEPOTS)
verifier("nom daté et propre", bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}_\d{6}_IMG-0042\.jpg", photo.name)), True)
verifier("le contenu tel quel", photo.read_bytes(), b"\xff\xd8 photo")
encore = poche.deposer(b"autre", "IMG 0042.JPG")
verifier("jamais par-dessus un autre", (encore != photo, photo.read_bytes()), (True, b"\xff\xd8 photo"))
verifier("un nom qui remonte les dossiers reste dedans", poche.deposer(b"x", "../../../etc/passe.txt").parent, poche.DEPOTS)
refuse("fichier vide", lambda: poche.deposer(b"", "a.jpg"))
refuse("un programme", lambda: poche.deposer(b"MZ", "outil.exe"))
refuse("sans extension", lambda: poche.deposer(b"x", "script"))
max_depot = config.DEPOT_MAX_MO
config.DEPOT_MAX_MO = 1e-6
refuse("trop gros", lambda: poche.deposer(b"x" * 100, "gros.pdf"))
config.DEPOT_MAX_MO = max_depot

dehors = TMP / "dehors.pdf"
texte = tableau.message_avec_pieces("C'est quoi ?", [str(photo), str(dehors), 42], {"lat": 48.8566, "lon": 2.3522,
                                                                                    "precision": 12.4})
verifier("pièces et position en lignes qu'il connaît", texte.splitlines(), [
    f"[Pièce jointe envoyée depuis ton téléphone : {photo}]",
    "[Position de son téléphone : 48.85660, 2.35220 (± 12 m)]",
    "C'est quoi ?"])
verifier("rien d'écrit : il regarde ce que tu envoies",
         tableau.message_avec_pieces("", [str(photo)], None).splitlines()[-1], "(Rien d'écrit : regarde ce que je t'envoie.)")
verifier("une position absurde est ignorée", tableau.message_avec_pieces("salut", [], {"lat": 400, "lon": 2}), "salut")
verifier("une position mal formée est ignorée", tableau.message_avec_pieces("salut", "x", {"lat": "nord"}), "salut")
verifier("rien du tout : rien", tableau.message_avec_pieces("  ", None, None), "")
verifier(f"au plus {tableau.PIECES_MAX} pièces", tableau.message_avec_pieces(
    "x", [str(photo)] * 20, None).count("Pièce jointe"), tableau.PIECES_MAX)


print(f"\n{'✅' if not echecs else '❌'} mobile : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(1 if echecs else 0)
