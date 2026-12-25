"""« Regarde avec moi » (endirect.py) : ce qu'il reconnaît, ce qui part chez Gemini, ce qu'il fait de ce qui revient,
et ses gestes, avec les mêmes refus que les ordres simples.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_endirect.py

Rien ne part pour de vrai : le websocket est un faux qui joue un scénario, le micro, le haut-parleur, l'écran et les
clics aussi.
"""

import asyncio
import base64
import json
import time
import os
import threading

threading.Timer(90, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

import numpy as np  # noqa: E402

from jervis import config, endirect, instantane, permissions, vision  # noqa: E402
from jervis.vision import Texte, Vue  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


# ── ce qui l'ouvre, ce qui le ferme ──
for phrase in ("Steve, regarde avec moi", "regarde ça avec moi", "on regarde ensemble", "regardons ensemble",
               "passe en direct", "mode direct", "regarde un peu avec moi stp",
               # ce qui n'ouvrait pas le direct le 20 décembre (Claude répondait, sans voir la vidéo) :
               "Steve, est-ce que tu peux mettre une vidéo et de le regarder avec moi ?",
               "Là tu vois la vidéo en direct ou", "regarde-le avec moi", "tu peux regarder la vidéo avec moi",
               "regarde la vidéo", "regarde ce live", "regarde le match"):
    verifier(f"ouvre : {phrase}", endirect.demande(phrase), True)
for phrase in ("regarde mes mails", "regarde l'écran", "qu'est-ce que tu vois", "regarde la météo avec Paul",
               "on regarde un film ce soir ?", "direct à la télé", "on regarde une vidéo ce soir",
               "mets une vidéo YouTube", "regarde la page des offres"):
    verifier(f"n'ouvre pas : {phrase}", endirect.demande(phrase), False)
for phrase in ("C'est bon.", "ok merci c'est bon", "merci, c'est tout", "arrête de regarder", "ça ira merci Steve",
               "fin du direct", "bon c'est bon"):
    verifier(f"ferme : {phrase}", endirect.fin(phrase), True)
for phrase in ("c'est bon tu peux cliquer", "est-ce que c'est bon ?", "attends", "c'est bon signe ça",
               "non c'est pas tout"):
    verifier(f"ne ferme pas : {phrase}", endirect.fin(phrase), False)

# ── le son : 24 kHz de Gemini → 48 kHz du haut-parleur, sans clic entre deux morceaux ──
d = endirect.Doubleur()
a = d(np.array([0, 16384, 16384], dtype="<i2").tobytes())
verifier("deux fois plus d'échantillons", len(a), 6)
verifier("le milieu entre deux échantillons", a.tolist(), [0.0, 0.0, 0.25, 0.5, 0.5, 0.5])
b = d(np.array([0], dtype="<i2").tobytes())
verifier("le morceau suivant part du dernier d'avant", b.tolist(), [0.25, 0.0])
verifier("un octet seul en trop : ignoré", len(d(b"\x01\x00\x02")), 2)
verifier("rien : rien", len(d(b"")), 0)

# ── le premier message : le modèle, sa voix en français, ses outils, une petite fenêtre ──
r = endirect.reglage()["setup"]
verifier("modèle", r["model"], f"models/{config.ENDIRECT_MODELE}")
verifier("réponse en voix", r["generationConfig"]["responseModalities"], ["AUDIO"])
verifier("la langue (sinon accent américain)", r["generationConfig"]["speechConfig"]["languageCode"],
         config.ENDIRECT_LANGUE)
verifier("sa voix", r["generationConfig"]["speechConfig"]["voiceConfig"]["prebuiltVoiceConfig"]["voiceName"],
         config.ENDIRECT_VOIX)
verifier("ses outils", [f["name"] for f in r["tools"][0]["functionDeclarations"]],
         ["cliquer", "touches", "ouvrir_page", "ecrire", "geste", "cliquer_point", "confier_a_steve", "terminer"])
verifier("la fenêtre glisse (sans ça : 2 min avec images)",
         r["contextWindowCompression"], {"triggerTokens": str(config.ENDIRECT_CONTEXTE),
                                         "slidingWindow": {"targetTokens": str(config.ENDIRECT_CONTEXTE // 3)}})
verifier("transcriptions demandées", (r["inputAudioTranscription"], r["outputAudioTranscription"]), ({}, {}))
verifier("session neuve", r["sessionResumption"], {})
verifier("reprise avec le jeton", endirect.reglage("h1")["setup"]["sessionResumption"], {"handle": "h1"})
verifier("pas de résolution imposée par défaut", "mediaResolution" in r["generationConfig"], False)
config.ENDIRECT_RESOLUTION = "low"
verifier("…ou celle du réglage", endirect.reglage()["setup"]["generationConfig"]["mediaResolution"],
         "MEDIA_RESOLUTION_LOW")
config.ENDIRECT_RESOLUTION = ""
t = r["realtimeInputConfig"]
verifier("le tour part dès que ta phrase s'arrête (à la Skydive)", t["automaticActivityDetection"],
         {"endOfSpeechSensitivity": "END_SENSITIVITY_HIGH", "silenceDurationMs": config.ENDIRECT_PAUSE_MS,
          "prefixPaddingMs": 100})
verifier("…tu le coupes en parlant", t["activityHandling"], "START_OF_ACTIVITY_INTERRUPTS")
verifier("…il voit l'écran même pendant les silences", t["turnCoverage"], "TURN_INCLUDES_ALL_INPUT")
config.ENDIRECT_PAUSE_MS, config.ENDIRECT_TOUT_VOIR = 0, False
t = endirect.reglage()["setup"]["realtimeInputConfig"]
verifier("pause 0 : celle de Gemini ; sans « tout voir » : rien d'imposé",
         (t["automaticActivityDetection"], "turnCoverage" in t), ({}, False))
config.ENDIRECT_PAUSE_MS, config.ENDIRECT_TOUT_VOIR = 500, True
verifier("les consignes en français, masques compris", "rectangles noirs" in endirect.consignes(), True)
verifier("les consignes : les numéros jaunes, pas de coordonnées devinées",
         all(m in endirect.consignes() for m in ("NUMÉRO", "`cliquer`", "ecran_apres", "cmd+w")), True)
m = json.loads(endirect.audio(b"\x01\x02"))["realtimeInput"]["audio"]
verifier("le son part en PCM 16 kHz", (base64.b64decode(m["data"]), m["mimeType"]), (b"\x01\x02", "audio/pcm;rate=16000"))
m = json.loads(endirect.image(b"JPEG"))["realtimeInput"]["video"]
verifier("l'image part en JPEG", (base64.b64decode(m["data"]), m["mimeType"]), (b"JPEG", "image/jpeg"))

# ── ses clics : de 0 à 1000 sur l'image → l'écran filmé ──
ecran = Vue(0, "Safari", [Texte("Payer 49 €", 700, 400, 100, 20), Texte("Vidéos", 100, 100, 60, 14)], "YouTube",
            1, (0.0, 0.0, 1512.0, 982.0))
verifier("le milieu de l'image", endirect.point_ecran(500, 500, ecran), (756.0, 491.0))
verifier("un second écran à droite", endirect.point_ecran(0, 1000, Vue(0, ecran=(1512.0, -100.0, 1920.0, 1080.0))),
         (1512.0, 980.0))
verifier("hors de l'image", endirect.point_ecran(1200, 10, ecran), None)
verifier("écran inconnu", endirect.point_ecran(10, 10, Vue(0)), None)
verifier("pas de vue", endirect.point_ecran(10, 10, None), None)

clics: list = []
sous_le_point = {"app": "Safari"}
vision.vue = lambda age_max=None: ecran
vision.cliquer = lambda x, y: clics.append((round(x), round(y))) or True
vision.app_au_point = lambda x, y: sous_le_point["app"]
noms_sous_le_point: list = []
endirect.libelles_au_point = lambda x, y: noms_sous_le_point
verifier("aucune image partie : pas de clic", endirect.cliquer_point(300, 500, "la vignette")["fait"], False)
endirect._vu["vue"] = Vue(0, "Safari", [], "YouTube", 1, (0.0, 0.0, 1512.0, 982.0))  # l'image que Gemini a vue
verifier("une vignette : cliquée là où il faut", endirect.cliquer_point(300, 500, "la vignette"), {"fait": True})
verifier("…aux bons points", clics, [(454, 491)])
r = endirect.cliquer_point(495, 417, "le bouton")   # sur « Payer 49 € »
verifier("sur « Payer » : refusé", (r["fait"], clics[1:]), (False, []))
r = endirect.cliquer_point(100, 100, "le bouton envoyer")
verifier("ce qu'il dit viser engage : refusé", (r["fait"], clics[1:]), (False, []))
sous_le_point["app"] = "Messages"
r = endirect.cliquer_point(100, 100, "la photo")
verifier("dans Messages : refusé", (r["fait"], clics[1:]), (False, []))
sous_le_point["app"] = "Safari"
ecran.app = "Terminal"
r = endirect.cliquer_point(100, 100, "l'icône")
verifier("devant, un terminal : refusé", (r["fait"], clics[1:]), (False, []))
ecran.app = "Safari"
noms_sous_le_point[:] = ["bouton", "Supprimer la vidéo"]
r = endirect.cliquer_point(300, 500, "l'icône")
verifier("une icône sans texte, mais son bouton s'appelle « Supprimer » : refusé", (r["fait"], clics[1:]), (False, []))
noms_sous_le_point[:] = ["image", "Miniature : recette de crêpes"]
verifier("…une miniature au nom sans danger : cliquée", endirect.cliquer_point(300, 500, "la vignette"), {"fait": True})
del clics[1:]
ecran.titre = "Gmail"
r = endirect.cliquer_point(300, 500, "la vignette")
verifier("l'écran a changé depuis l'image vue par Gemini : refusé", (r["fait"], clics[1:]), (False, []))
ecran.titre = "YouTube"
verifier("x pas un nombre côté outil : refusé sans planter", endirect.point_ecran(-1, 5, ecran), None)

# ── cliquer : le numéro jaune (Set-of-Mark), relu à sa place d'en ce moment ──
from jervis.reperes import Repere  # noqa: E402


class FauxElement:
    def __init__(self, cadre):
        self.cadre_ = cadre

    def cadre(self):
        return self.cadre_


del clics[:]
noms_sous_le_point[:] = []
bouton = FauxElement((200.0, 100.0, 40.0, 20.0))
endirect._vu["reperes"] = [Repere(1, "AXButton", "Fermer l'onglet", 100, 100, 40, 20, element=bouton, rang=0),
                           Repere(2, "AXButton", "Payer", 300, 300, 60, 20, element=FauxElement((300, 300, 60, 20)),
                                  rang=0),
                           Repere(3, "texte", "Crêpes", 500, 500, 50, 10)]
verifier("le 1 : cliqué à sa place relue (la page a bougé)", (endirect.cliquer_repere(1, "fermer"), clics),
         ({"fait": True}, [(220, 110)]))
verifier("un numéro qui n'existe pas : refusé", endirect.cliquer_repere(9)["fait"], False)
r = endirect.cliquer_repere(2, "le bouton")
verifier("le 2 s'appelle « Payer » : refusé", (r["fait"], clics[1:]), (False, []))
bouton.cadre_ = None
verifier("le 1 n'est plus là : refusé", endirect.cliquer_repere(1)["fait"], False)
bouton.cadre_ = (200.0, 100.0, 40.0, 20.0)
verifier("un texte lu : cliqué s'il est toujours là", endirect.cliquer_repere(3, "la recette")["fait"], False)
ecran.textes.append(Texte("Crêpes", 505, 502, 50, 10))
verifier("…le même texte relu à côté : cliqué", (endirect.cliquer_repere(3, "la recette"), clics[-1]),
         ({"fait": True}, (530, 507)))
ecran.titre = "Gmail"
verifier("l'écran a changé depuis l'image : refusé", endirect.cliquer_repere(1)["fait"], False)
ecran.titre = "YouTube"
ecran.app = "Messages"
endirect._vu["vue"].app = "Messages"
verifier("dans Messages : refusé", endirect.cliquer_repere(1)["fait"], False)
ecran.app = endirect._vu["vue"].app = "Safari"
ecran.textes.pop()
del clics[:]

# ── l'aimant : un point deviné tout près d'un bouton numéroté va au bouton ──
verifier("2 points à gauche de la croix : c'est le 1", endirect.repere_sous(98, 112, endirect._vu["reperes"]).n, 1)
verifier("loin de tout repère : aucun", endirect.repere_sous(700, 700, endirect._vu["reperes"]), None)
lecteur = Repere(4, "AXGroup", "Lecteur vidéo", 50, 50, 900, 500)
verifier("un grand lecteur vidéo n'aimante pas (l'endroit compte)", endirect.repere_sous(700, 400, [lecteur]), None)
verifier("le plus petit des deux sous le point",
         endirect.repere_sous(110, 105, [Repere(5, "AXLink", "Onglet", 90, 95, 200, 40), *endirect._vu["reperes"]]).n, 1)
r = endirect.cliquer_point(98 / 1512 * 1000, 112 / 982 * 1000, "croix de l'onglet")
verifier("cliquer_point près de la croix : cliquée au milieu du bouton, relu à sa place",
         (r, clics), ({"fait": True, "repere": 1}, [(220, 110)]))
r = endirect.cliquer_point(330 / 1512 * 1000, 310 / 982 * 1000, "le bouton")
verifier("…près de « Payer » : refusé comme le repère", (r["fait"], clics[1:]), (False, []))
verifier("…loin des repères : le point tel quel", (endirect.cliquer_point(300, 500, "la vignette"), clics[1:]),
         ({"fait": True}, [(454, 491)]))
del clics[:]

# ── touches, ouvrir_page, ecrire ──
verifier("« cmd+w »", endirect.lire_touches("cmd+w")[:2], ("cmd", "w"))
verifier("« ⌘⇧T »", endirect.lire_touches("⌘⇧T")[:3], ("cmd+maj", "t", 0x100000 | 0x20000))
verifier("« Entrée »", endirect.lire_touches("Entrée")[1:], ("entree", 0, 36))
verifier("« commande L »", endirect.lire_touches("commande L")[3], 37)
verifier("une touche inconnue", endirect.lire_touches("cmd+banane"), None)
from jervis import ax  # noqa: E402
vrais_ax = ax.pid_devant, ax.raccourci, ax.application, ax.taper
envoyees: list = []
ax.pid_devant = lambda: 42
ax.raccourci = lambda pid, code, drapeaux=0: envoyees.append((pid, code, drapeaux)) or True
verifier("cmd+w : envoyé à l'app devant", (endirect.touches("cmd+w"), envoyees), ({"fait": True}, [(42, 13, 0x100000)]))
for combi in ("cmd+q", "cmd+option+echap", "cmd+effacer", "cmd+maj+effacer"):
    verifier(f"{combi} : refusé", endirect.touches(combi)["fait"], False)
# Un seul nom par touche : « retour » est Entrée, « esc » Échap. Et ⌘ + q/effacer/échap, quels que soient les
# autres modificateurs.
verifier("« cmd+retour » : c'est Entrée", endirect.lire_touches("cmd+retour")[1], "entree")
verifier("« cmd+option+esc » : c'est Échap", endirect.lire_touches("cmd+option+esc")[1], "echap")
for combi in ("cmd+retour", "ctrl+return", "cmd+option+esc", "cmd+ctrl+option+q", "cmd+option+maj+q",
              "cmd+ctrl+effacer", "cmd+maj+backspace", "cmd+option+w", "cmd+maj+w"):
    verifier(f"{combi} : refusé", endirect.touches(combi)["fait"], False)
for combi in ("cmd+entree", "ctrl+entree", "maj+entree"):
    verifier(f"{combi} (envoie souvent) : refusé", endirect.touches(combi)["fait"], False)
ecran.app = "Terminal"
verifier("dans un terminal : pas de touche", endirect.touches("entree")["fait"], False)
ecran.app = "Safari"
verifier("toujours une seule touche partie", len(envoyees), 1)

verifier("un domaine nu : https", endirect.adresse_web("youtube.com"), "https://youtube.com")
verifier("une adresse complète : telle quelle", endirect.adresse_web("https://fr.wikipedia.org/wiki/Paris"),
         "https://fr.wikipedia.org/wiki/Paris")
verifier("des mots : une recherche Google", endirect.adresse_web("météo Paris"),
         "https://www.google.com/search?q=m%C3%A9t%C3%A9o+Paris")
for lien in ("javascript:alert(1)", "file:///etc/passwd", "x-apple.systempreferences:"):
    verifier(f"pas une page web : {lien}", endirect.adresse_web(lien), None)


class FauxChamp:
    def __init__(self, sous_role, role="AXTextField", titre=None):
        self.sous_role, self.role, self.titre = sous_role, role, titre

    def texte(self, attribut):
        return {"AXSubrole": self.sous_role, "AXRole": self.role, "AXTitle": self.titre}.get(attribut)


class FausseApp:
    champ = FauxChamp(None)

    def element(self, attribut):
        return self.champ if attribut == "AXFocusedUIElement" else None


tapes: list = []
ax.application = lambda pid, patience=2.0: FausseApp()
ax.taper = lambda pid, texte="", entree=False: tapes.append((texte, entree)) or True
verifier("écrire dans le champ actif", (endirect.ecrire("crêpes", True), tapes), ({"fait": True}, [("crêpes", True)]))
verifier("un numéro de carte : refusé", endirect.ecrire("4970 1012 3456 7890")["fait"], False)
FausseApp.champ = FauxChamp("AXSecureTextField")
verifier("un champ de mot de passe : refusé", endirect.ecrire("secret")["fait"], False)
FausseApp.champ = FauxChamp(None, role="AXTextArea")
verifier("Entrée dans une zone de message : refusée", endirect.ecrire("salut", True)["fait"], False)
FausseApp.champ = FauxChamp(None)
for lien in ("javascript:alert(1)", "file:///etc/passwd", " data:text/html,x"):
    verifier(f"taper « {lien} » : refusé", endirect.ecrire(lien, True)["fait"], False)
FausseApp.champ = FauxChamp(None, role="AXButton", titre="Envoyer")
verifier("Entrée sur « Envoyer » : refusée", endirect.touches("entree")["fait"], False)
verifier("espace sur « Envoyer » : refusé", endirect.touches("espace")["fait"], False)
FausseApp.champ = None
verifier("aucun champ actif : refusé", endirect.ecrire("x")["fait"], False)
verifier("espace sans élément actif (pause d'une vidéo) : envoyé", endirect.touches("espace")["fait"], True)
verifier("rien de plus tapé", len(tapes), 1)
ax.pid_devant, ax.raccourci, ax.application, ax.taper = vrais_ax

# ── ses gestes : par le chemin des ordres simples ──
gestes: list = []
vrai_demande, vrai_executer = instantane.demande, instantane.executer
instantane.executer = lambda action, depuis=None: gestes.append(action) or ""
verifier("« descends » : fait", endirect.faire_geste("descends"), {"fait": True})
verifier("…par instantane", gestes[0].genre, "defiler")
verifier("« écris un mail » : pas un geste", endirect.faire_geste("écris un mail à Paul")["fait"], False)
verifier("l'heure : pas un geste", endirect.faire_geste("quelle heure est-il")["fait"], False)
instantane.executer = lambda action, depuis=None: None
verifier("geste raté ou refusé : dit", endirect.faire_geste("clique sur Supprimer")["fait"], False)
instantane.demande, instantane.executer = vrai_demande, vrai_executer


# ── la session, contre un faux Gemini ──
FIN = object()


class Pause:
    def __init__(self, s: float) -> None:
        self.s = s


class FauxWS:
    """Rend setupComplete au premier message, puis son scénario (dicts, Pause, FIN = fermé par le serveur)."""

    def __init__(self, scenario, code=1000, binaire=False) -> None:
        self.envoyes: list = []
        self.q: asyncio.Queue = asyncio.Queue()
        self.scenario, self.close_code, self.binaire, self.ferme = list(scenario), code, binaire, False
        self.avant_pret: list = []

    async def send_str(self, s: str) -> None:
        d = json.loads(s)
        self.envoyes.append(d)
        if "setup" in d:
            await self.q.put({"setupComplete": {}})
            for m in self.scenario:
                await self.q.put(m)

    async def close(self) -> None:
        self.ferme = True

    def __aiter__(self):
        return self

    async def __anext__(self):
        while True:
            m = await self.q.get()
            if m is FIN:
                raise StopAsyncIteration
            if isinstance(m, Pause):
                await asyncio.sleep(m.s)
                continue
            t = json.dumps(m)
            return t.encode() if self.binaire else t


def son(*valeurs) -> dict:
    pcm = np.array(valeurs, dtype="<i2").tobytes()
    return {"serverContent": {"modelTurn": {"parts": [{"inlineData": {"mimeType": "audio/pcm;rate=24000",
                                                                      "data": base64.b64encode(pcm).decode()}}]}}}


def dit(qui: str, texte: str) -> dict:
    return {"serverContent": {f"{qui}Transcription": {"text": texte}}}


def lancer(prises, images=(b"JPEG1",), etat_ecran=None):
    """Une session sur les faux websockets `prises` (un par connexion). Rend (bilan, joue, coupes, journal, ws)."""
    joue, coupes, journal = [], [], []
    a_donner = list(images)
    del apres_demandes[:]
    file = list(prises)

    async def ouvrir():
        if not file:
            raise OSError("plus de connexion")
        return file.pop(0)

    def micro():
        threading.Event().wait(0.02)
        return np.full(1280, 7, dtype=np.int16)

    def image_ecran(apres=None):
        if apres is not None:                   # l'écran d'après un geste
            apres_demandes.append(apres)
            return b"APRES"
        return a_donner.pop(0) if a_donner else b""

    s = endirect.Session(ouvrir, micro, joue.append, lambda: coupes.append(1), image_ecran, journal.append,
                         etat_ecran=etat_ecran)
    return asyncio.run(s.lancer()), joue, coupes, journal


apres_demandes: list = []
gestes_faits: list = []
endirect.faire_geste = lambda ordre: gestes_faits.append(ordre) or {"fait": True}

# Une conversation : il entend, voit, répond de sa voix, fait un geste, et « c'est bon » le ferme
ws = FauxWS([Pause(0.4), dit("input", "Descends "), dit("input", "un peu"),
             son(0, 16384), dit("output", "Je descends."),
             {"toolCall": {"functionCalls": [{"id": "a1", "name": "geste", "args": {"ordre": "descends un peu"}}]}},
             {"serverContent": {"turnComplete": True}, "usageMetadata": {"totalTokenCount": 1234}},
             Pause(0.2), {"serverContent": {"interrupted": True}},
             dit("input", " C'est bon, merci.")], binaire=True)
bilan, joue, coupes, journal = lancer([ws])
verifier("fermé par « c'est bon »", bilan.raison, "fin")
verifier("le réglage part en premier", "setup" in ws.envoyes[0], True)
verifier("le son de ton micro part", any("realtimeInput" in e and "audio" in e["realtimeInput"] for e in ws.envoyes),
         True)
verifier("…tel quel (16 bits)", next(base64.b64decode(e["realtimeInput"]["audio"]["data"])[:2] for e in ws.envoyes
                                     if "realtimeInput" in e and "audio" in e["realtimeInput"]), b"\x07\x00")
verifier("l'image de l'écran part une fois (b\"\" : rien ne part), puis celle d'après son geste",
         [base64.b64decode(e["realtimeInput"]["video"]["data"]) for e in ws.envoyes
          if "realtimeInput" in e and "video" in e["realtimeInput"]], [b"JPEG1", b"APRES"])
verifier("…comptées", bilan.images, 2)
i_apres = next(i for i, e in enumerate(ws.envoyes) if "realtimeInput" in e and "video" in e["realtimeInput"]
               and base64.b64decode(e["realtimeInput"]["video"]["data"]) == b"APRES")
verifier("…juste avant sa réponse (il vérifie sur l'image fraîche)", "toolResponse" in ws.envoyes[i_apres + 1], True)
verifier("…une image prise après le geste", len(apres_demandes), 1)
verifier("sa voix au haut-parleur, en 48 kHz", [len(x) for x in joue], [4])
verifier("le chrono du direct : sa voix, puis le geste rendu (mesures, pas devinées)",
         ([l for l in journal if "⏱ direct : sa voix" in l and "s après ta dernière parole" in l] != [],
          [l for l in journal if "⏱ direct : 1 geste(s) rendu(s) à Gemini en" in l] != []), (True, True))
verifier("tu le coupes, puis « c'est bon » : sa voix s'arrête les deux fois", coupes, [1, 1])
verifier("le geste fait par Steve", gestes_faits, ["descends un peu"])
reponse = next(e["toolResponse"] for e in ws.envoyes if "toolResponse" in e)
verifier("…et la réponse rendue à Gemini", reponse, {"functionResponses": [{"id": "a1", "name": "geste",
                                                                          "response": {"fait": True}}]})
verifier("ce qui s'est dit, dans l'ordre", bilan.echanges,
         ["Toi : Descends un peu", f"{config.PRENOM} : Je descends.", "Toi : C'est bon, merci."])
verifier("les jetons comptés", bilan.jetons, 1234)
verifier("au journal", any("(direct) : Je descends." in j for j in journal), True)
verifier("websocket fermé à la fin", ws.ferme, True)

# Rien n'est envoyé avant setupComplete
ws = FauxWS([{"toolCall": {"functionCalls": [{"id": "t", "name": "terminer", "args": {}}]}}])


async def sans_reponse(s, ws=ws):
    ws.envoyes.append(json.loads(s))    # le serveur ne répond jamais au réglage


ws.send_str = sans_reponse
config.ENDIRECT_SILENCE_S = 1.5
bilan, *_ = lancer([ws])
verifier("pas de setupComplete : rien d'autre ne part", [list(e) for e in ws.envoyes], [["setup"]])
verifier("…et le silence le ferme", bilan.raison, "silence")
config.ENDIRECT_SILENCE_S = 90

# Tu coupes le partage de l'écran pendant le direct : il se ferme tout de suite, sans attendre le silence
ws = FauxWS([{"setupComplete": {}}, Pause(3.0)])
s = endirect.Session(None, lambda: time.sleep(0.05) or np.zeros(1280, dtype=np.int16), lambda x: None, lambda: None,
                     lambda apres=None: None, lambda t: None, partage_coupe=lambda: True)


async def ouvrir_coupe(ws=ws):
    return ws


s._ouvrir = ouvrir_coupe
verifier("partage coupé : le direct se ferme", asyncio.run(s.lancer()).raison, "ecran")
vision._etat["coupe"] = True
verifier("…et un direct demandé par Claude ne le rouvre pas",
         (asyncio.run(endirect.regarder_avec_moi(None)).raison, vision.coupe()), ("ecran", True))
vision._etat["coupe"] = False

# Il confie la suite à Steve (Claude)
ws = FauxWS([dit("input", "Réponds à ce mail pour dire oui"), dit("output", "Je le confie à Steve."),
             {"toolCall": {"functionCalls": [{"id": "c", "name": "confier_a_steve",
                                              "args": {"consigne": "Réponds oui au mail de Paul ouvert à l'écran"}}]}}])
bilan, *_ = lancer([ws])
verifier("confié à Steve", (bilan.raison, bilan.consigne), ("confier", "Réponds oui au mail de Paul ouvert à l'écran"))
verifier("…sans réponse à Gemini (le direct s'arrête)", any("toolResponse" in e for e in ws.envoyes), False)
verifier("…avec ce qui s'est dit", "Réponds à ce mail" in bilan.resume(), True)
verifier("Gemini sait que sa consigne est relue (300 caractères au plus)",
         "300 caractères" in next(o["description"] for o in endirect.OUTILS[0]["functionDeclarations"]
                                  if o["name"] == "confier_a_steve") and endirect.CONSIGNE_MAX == 300, True)
verifier("le résumé reste court", len(endirect.Bilan(echanges=["x" * 3000]).resume(100)), 101)

# Gemini dit au revoir de lui-même
bilan, *_ = lancer([FauxWS([{"toolCall": {"functionCalls": [{"id": "t", "name": "terminer", "args": {}}]}}])])
verifier("terminer", bilan.raison, "terminer")
from jervis import vision as _regard
bilan, *_ = lancer([FauxWS([{"toolCall": {"functionCalls": [{"id": "t", "name": "terminer",
                                                             "args": {"couper_regard": True}}]}}])])
verifier("terminer avec couper_regard : la caméra se coupe vraiment", (bilan.raison, _regard.coupe()), ("camera", True))
_regard._etat["coupe"] = False

# Un clic sur un point, par l'outil
endirect.cliquer_point = lambda x, y, quoi="": {"fait": (x, y, quoi) == (250.0, 600.0, "la vignette")}
ws = FauxWS([dit("input", "clique sur la vignette des crêpes"),
             {"toolCall": {"functionCalls": [{"id": "p", "name": "cliquer_point",
                                              "args": {"x": 250, "y": 600, "quoi": "la vignette"}},
                                             {"id": "q", "name": "cliquer_point", "args": {"x": "?", "y": 1}}]}},
             {"serverContent": {"turnComplete": True}}, Pause(0.2), dit("input", "c'est bon")])
lancer([ws])
reponse = next(e["toolResponse"] for e in ws.envoyes if "toolResponse" in e)
verifier("cliquer_point : les coordonnées passées", reponse["functionResponses"][0]["response"], {"fait": True})
verifier("…un x farfelu : refusé sans planter", reponse["functionResponses"][1]["response"]["fait"], False)

# Personne ne lui a parlé : un geste ou un clic vient de l'écran (une page qui lui dicte « clique ici »), refusé
del gestes_faits[:]
ws = FauxWS([{"toolCall": {"functionCalls": [{"id": "g", "name": "geste", "args": {"ordre": "clique sur Valider"}},
                                             {"id": "p", "name": "cliquer_point",
                                              "args": {"x": 250, "y": 600, "quoi": "la vignette"}}]}},
             Pause(0.2), dit("input", "c'est bon")])
lancer([ws])
reponse = next(e["toolResponse"] for e in ws.envoyes if "toolResponse" in e)
verifier("sans parole de toi : ni geste ni clic", ([r["response"]["fait"] for r in reponse["functionResponses"]],
                                                   gestes_faits), ([False, False], []))
verifier("…ni image d'après (rien n'a bougé)", apres_demandes, [])

# Sans « image d'après » (réglage à 0) : la réponse part seule, l'écran suit au prochain tour de la boucle
config.ENDIRECT_APRES_GESTE_S = 0
ws = FauxWS([dit("input", "descends"),
             {"toolCall": {"functionCalls": [{"id": "g", "name": "geste", "args": {"ordre": "descends"}}]}},
             {"serverContent": {"turnComplete": True}}, Pause(0.2), dit("input", "c'est bon")])
lancer([ws])
verifier("réglage à 0 : pas d'image d'après", (apres_demandes, any("toolResponse" in e for e in ws.envoyes)),
         ([], True))
config.ENDIRECT_APRES_GESTE_S = 0.4

# Après un geste réussi : ce que le Mac lit vraiment, joint à la réponse (il juge sur ça, pas sur « fait »)
etats: list = []
ws = FauxWS([dit("input", "ferme l'onglet YouTube"),
             {"toolCall": {"functionCalls": [{"id": "k", "name": "touches", "args": {"combinaison": "cmd+w"}},
                                             {"id": "x", "name": "cliquer", "args": {"numero": "douze"}}]}},
             {"serverContent": {"turnComplete": True}}, Pause(0.2), dit("input", "c'est bon")])
vrai_touches = endirect.touches
endirect.touches = lambda combinaison: {"fait": combinaison == "cmd+w"}
lancer([ws], etat_ecran=lambda change: etats.append(change) or {"ecran_change": change, "onglets": ["Gmail"]})
endirect.touches = vrai_touches
reponse = next(e["toolResponse"] for e in ws.envoyes if "toolResponse" in e)["functionResponses"]
verifier("ecran_apres joint au geste réussi", reponse[0]["response"],
         {"fait": True, "ecran_apres": {"ecran_change": True, "onglets": ["Gmail"]}})
verifier("…pas au raté (numéro farfelu)", ("ecran_apres" in reponse[1]["response"], reponse[1]["response"]["fait"]),
         (False, False))
verifier("…lu une fois, après l'image d'après", etats, [True])
ws = FauxWS([{"toolCall": {"functionCalls": [{"id": "o", "name": "ouvrir_page", "args": {"adresse": "x.com"}},
                                             {"id": "e", "name": "ecrire", "args": {"texte": "a"}},
                                             {"id": "k", "name": "touches", "args": {"combinaison": "cmd+w"}}]}},
             Pause(0.2), dit("input", "c'est bon")])
lancer([ws])
reponse = next(e["toolResponse"] for e in ws.envoyes if "toolResponse" in e)["functionResponses"]
verifier("sans parole de toi : ni page, ni texte, ni touche", [r["response"]["fait"] for r in reponse],
         [False, False, False])

# goAway : il se reconnecte avec le jeton de reprise, et la conversation continue
ws1 = FauxWS([{"sessionResumptionUpdate": {"newHandle": "h1", "resumable": True}}, Pause(0.1),
              {"goAway": {"timeLeft": "50s"}}])
ws2 = FauxWS([dit("input", "c'est tout")])
bilan, *_ = lancer([ws1, ws2])
verifier("reprise après goAway", bilan.raison, "fin")
verifier("…avec le jeton", ws2.envoyes[0]["setup"]["sessionResumption"], {"handle": "h1"})
verifier("…la première connexion fermée", ws1.ferme, True)

# Coupé sans jeton : fini, raison dite
bilan, *_ = lancer([FauxWS([FIN], code=1008)])
verifier("coupé sans jeton", bilan.raison, "coupe")
verifier("…le code dans l'erreur", "1008" in bilan.erreur, True)
bilan, *_ = lancer([])
verifier("pas de connexion : panne", (bilan.raison, "plus de connexion" in bilan.erreur), ("panne", True))

# Il retombe sans cesse : il n'insiste pas indéfiniment
prises = [FauxWS([{"sessionResumptionUpdate": {"newHandle": f"h{i}"}}, FIN]) for i in range(10)]
bilan, *_ = lancer(prises)
verifier("6 connexions au plus", (bilan.raison, sum(bool(w.envoyes) for w in prises)), ("coupe", 6))

# Un jeton « non reprenable » n'est pas gardé
bilan, *_ = lancer([FauxWS([{"sessionResumptionUpdate": {"newHandle": "", "resumable": False}}, FIN])])
verifier("non reprenable : pas de reprise", bilan.raison, "coupe")

# ── sa clé ──
config.GEMINI_CLE = "AIza-reglage"
verifier("la clé du réglage d'abord", asyncio.run(endirect.cle()), "AIza-reglage")
config.GEMINI_CLE = ""
from jervis import apis  # noqa: E402


async def trousseau(site):
    return "AIza-trousseau" if site == "googleapis.com" else None


apis._trousseau_retrouver = trousseau
verifier("sinon celle du Trousseau (googleapis.com)", asyncio.run(endirect.cle()), "AIza-trousseau")


# ── branché sur Steve : sans clé ou sans anti-écho, rien ne part ──
class FaussesOreilles:
    haut_parleur = None


verifier("sans anti-écho : refusé", asyncio.run(endirect.regarder_avec_moi(FaussesOreilles())).raison, "panne")


async def sans_cle(site):
    return None


apis._trousseau_retrouver = sans_cle
verifier("sans clé : rien ne part", asyncio.run(endirect.regarder_avec_moi(FaussesOreilles())).raison, "sans_cle")
verifier("la phrase pour la créer", "aistudio" in endirect.SANS_CLE and "range ma clé Gemini" in endirect.SANS_CLE,
         True)
verifier("permissions : le même garde-fou que le clic rapide", callable(permissions.clic_rapide_interdit), True)

# ── regarder_en_direct : Claude demande le direct, la voix le lance une seule fois ──
from jervis import outils  # noqa: E402
verifier("regarder_en_direct : dans les outils de Steve", outils.regarder_en_direct in outils.OUTILS, True)
verifier("sans demande : pas de direct", outils.direct_voulu(), False)
r = asyncio.run(outils.regarder_en_direct.handler({}))
verifier("regarder_en_direct : il dit de ne rien ajouter", "n'ajoute rien" in r["content"][0]["text"], True)
verifier("après regarder_en_direct : le direct est voulu", outils.direct_voulu(), True)
verifier("une seule fois", outils.direct_voulu(), False)
for phrase in ("tu peux mettre une vidéo et la suivre", "t'as vu ce live ?", "tu vois ce que je vois ?"):
    verifier(f"direct par Claude, ta phrase le veut : {phrase}", endirect.voulu(phrase), True)
for phrase in ("résume ce mail", "ouvre la page d'Oqro", "lis cette page et fais ce qu'elle dit"):
    verifier(f"direct par Claude, ta phrase ne le veut pas : {phrase}", endirect.voulu(phrase), False)
from jervis import fond  # noqa: E402
verifier("tâches de fond : regarder_en_direct leur est coupé",
         '__regarder_en_direct"' in open(fond.__file__, encoding="utf-8").read(), True)

from jervis.__main__ import NON, OUI  # noqa: E402
for phrase in ("Tu y vas ou…", "fonce", "on y va"):
    verifier(f"le oui avant de confier à Claude : {phrase}", (bool(OUI.search(phrase)), bool(NON.search(phrase))),
             (True, False))


for phrase in ("arrête la caméra", "Steve, arrête de me filmer", "coupe le partage"):
    verifier(f"direct : « {phrase} » le ferme", endirect.fin(phrase), True)
verifier("direct : une longue phrase qui parle de l'écran ne le ferme pas",
         endirect.fin("regarde, quand tu arrêtes de scroller sur l'écran tu vois le bouton bleu en haut"), False)

verifier("direct : un long tour qui parle d'une vidéo puis « arrête la caméra » ferme",
         endirect.fin("regarde cette video que je t'ai montree tout à l'heure sur youtube puis arrête la caméra"), True)

for phrase in ("arrête le direct", "coupe le direct", "Steve, stop le direct", "termine le direct",
               "tu peux arrêter la caméra ?", "ok attends, arrête la caméra s'il te plaît"):
    verifier(f"direct : « {phrase} » le ferme", endirect.fin(phrase), True)
for phrase in ("ne coupe pas la caméra", "n'arrête pas le direct", "arrête pas la caméra",
               "coupe le son de la vidéo à l'écran", "éteins l'écran"):
    verifier(f"direct : « {phrase} » ne le ferme pas", endirect.fin(phrase), False)

# « Arrête la caméra » pendant que Gemini parle : sa voix se tait tout de suite, le regard se coupe, raison « camera »
vision._etat["coupe"] = False
ws = FauxWS([son(0, 16384), dit("output", "Je regarde la vidéo avec"), dit("input", " Arrête la caméra.")])
bilan, joue, coupes, journal = lancer([ws])
verifier("« arrête la caméra » : fermé, sa voix coupée, le regard coupé", (bilan.raison, coupes, vision.coupe()),
         ("camera", [1], True))
vision._etat["coupe"] = False
verifier("les consignes de Gemini : « arrête la caméra » → terminer", "arrête la caméra" in endirect.consignes(),
         True)

print(f"\n{'✅' if not echecs else '❌'} direct : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
