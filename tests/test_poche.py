"""Steve sur ton téléphone (poche.py) : le code à 6 chiffres, le cookie, ta voix en WAV, et ce que le serveur du
tableau de bord laisse voir à un téléphone (arrivé par tailscale serve) ou à personne.

    cd ~/Jervis && PYTHONPATH=. .venv/bin/python tests/test_poche.py

Sans Tailscale ni micro ni Whisper : un faux nom sur le réseau, un faux programme tailscale, une fausse
transcription, et les téléphones connus rangés dans un dossier temporaire (jamais dans ton espace).
"""

import asyncio
import http.client
import io
import json
import os
import socket
import stat
import tempfile
import threading
import time
import types
import wave
from pathlib import Path

threading.Timer(40, lambda: (print("⏰ bloqué", flush=True), os._exit(2))).start()

from jervis import chat, config, poche, tableau  # noqa: E402

echecs: list[str] = []
total = 0


def verifier(nom: str, obtenu, attendu) -> None:
    global total
    total += 1
    if obtenu != attendu:
        echecs.append(nom)
        print(f"❌ {nom}\n     obtenu  : {obtenu!r}\n     attendu : {attendu!r}")


dossier = Path(tempfile.mkdtemp(prefix="jervis-poche-"))
poche.FICHIER = dossier / "telephones.json"     # jamais tes vrais téléphones
config.TELEPHONE = True
config.TELEPHONE_HOTE = "mac.exemple.ts.net"   # le nom du Mac sur le réseau Tailscale, sans lancer tailscale
HOTE = config.TELEPHONE_HOTE


def wav(secondes: float = 0.5, frequence: int = config.SAMPLE_RATE, canaux: int = 1) -> bytes:
    tampon = io.BytesIO()
    with wave.open(tampon, "wb") as f:
        f.setnchannels(canaux)
        f.setsampwidth(2)
        f.setframerate(frequence)
        f.writeframes(b"\x01\x00" * int(secondes * frequence) * canaux)
    return tampon.getvalue()


# --- 1. Le nom sur le réseau Tailscale -----------------------------------------------------------------------------
verifier("le Host de tailscale serve est reconnu (avec ou sans :443, majuscules)",
         [poche.vient_du_telephone(h) for h in (HOTE, f"{HOTE}:443", HOTE.upper())], [True, True, True])
verifier("un autre nom, un nom bizarre ou rien : non",
         [poche.vient_du_telephone(h) for h in ("autre.ts.net", "127.0.0.1:8765", "", "mac exemple")],
         [False, False, False, False])
config.TELEPHONE = False
verifier("JERVIS_TELEPHONE=non : plus aucun téléphone", poche.vient_du_telephone(HOTE), False)
config.TELEPHONE = True

# --- 2. Le code et le cookie --------------------------------------------------------------------------------------
def faux(code: str) -> str:
    return f"{(int(code) + 1) % 10 ** 6:06d}"


code = poche.nouveau_code()
verifier("le code : six chiffres", (len(code), code.isdigit()), (6, True))
verifier("un mauvais code ne donne rien", poche.essayer_code(faux(code), "iPhone"), None)
jeton = poche.essayer_code(code, "iPhone")
verifier("le bon code donne un jeton", isinstance(jeton, str) and len(jeton) >= 40, True)
verifier("… une seule fois", poche.essayer_code(code, "iPhone"), None)
verifier("seule son empreinte est rangée", jeton in poche.FICHIER.read_text(encoding="utf-8"), False)
verifier("telephones.json : toi seul le lis", stat.S_IMODE(poche.FICHIER.stat().st_mode), 0o600)
verifier("le cookie le reconnaît", poche.connu(f"autre=1; {poche.COOKIE}={jeton}"), True)
verifier("un cookie inventé, vide ou cassé : non",
         [poche.connu(c) for c in (f"{poche.COOKIE}=invente", "", f"{poche.COOKIE}={'x' * 200}", '"; =;')],
         [False] * 4)
verifier("le cookie : HttpOnly, Secure, SameSite=Strict",
         all(m in poche.cookie(jeton) for m in ("HttpOnly", "Secure", "SameSite=Strict", "Path=/")), True)

code = poche.nouveau_code()
for _ in range(poche.ESSAIS):
    poche.essayer_code(faux(code))
verifier(f"{poche.ESSAIS} mauvais codes : le bon ne vaut plus rien", poche.essayer_code(code), None)
code = poche.nouveau_code()
poche._code["jusqu_a"] = time.monotonic() - 1
verifier("un code expiré ne vaut plus rien", poche.essayer_code(code), None)
ancien = poche.nouveau_code()
nouveau = poche.nouveau_code()
verifier("un code neuf remplace l'ancien", (poche.essayer_code(ancien) if ancien != nouveau else None), None)
verifier("des tirets ou des espaces dans le code passent", isinstance(poche.essayer_code(
    f"{nouveau[:3]} {nouveau[3:]}"), str), True)
for _ in range(poche.APPAREILS_MAX + 3):
    poche.essayer_code(poche.nouveau_code(), "iPad")
verifier(f"au plus {poche.APPAREILS_MAX} appareils : les plus anciens sont oubliés", poche.combien(),
         poche.APPAREILS_MAX)
verifier("le premier iPhone a été oublié", poche.connu(f"{poche.COOKIE}={jeton}"), False)
verifier("le nom de l'appareil, et rien de plus",
         [poche.nom_appareil(a) for a in ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0)", "Linux; Android 14", "curl/8")],
         ["iPhone", "Android", "téléphone"])
verifier("oublier tous les téléphones", (poche.oublier(), poche.combien()), (poche.APPAREILS_MAX, 0))

# --- 3. Ta voix ---------------------------------------------------------------------------------------------------
verifier("un WAV 16 kHz mono 16 bits se lit", len(poche.audio_du_wav(wav(0.5))), config.SAMPLE_RATE // 2)
for nom, donnees in (("44,1 kHz", wav(0.5, 44100)), ("stéréo", wav(0.5, canaux=2)), ("pas un WAV", b"RIFFxxxx"),
                     ("trop long", wav(config.TELEPHONE_PAROLE_MAX_S + 6))):
    try:
        poche.audio_du_wav(donnees)
        verifier(f"audio refusé : {nom}", "lu", "refusé")
    except ValueError:
        verifier(f"audio refusé : {nom}", "refusé", "refusé")

# --- 4. L'icône -------------------------------------------------------------------------------------------------
png = poche.icone()
verifier("l'icône : un PNG de 180 px", (png[:8], int.from_bytes(png[16:20], "big")), (b"\x89PNG\r\n\x1a\n", 180))
import zlib as _zlib
def _pixels(donnees: bytes) -> tuple[int, int, bytes]:
    """Le côté, le genre de couleur et les pixels bruts d'un PNG de poche.icone (un seul bloc IDAT, sans filtre)."""
    debut = donnees.index(b"IDAT") + 4
    return (int.from_bytes(donnees[16:20], "big"), donnees[25],
            _zlib.decompress(donnees[debut:debut + int.from_bytes(donnees[debut - 8:debut - 4], "big")]))
cote, genre, brut = _pixels(poche.icone(64, mac=True))
ligne = 1 + 4 * cote
coin, centre = brut[1:5], brut[ligne * (cote // 2) + 1 + 4 * (cote // 2):][:4]
verifier("l'icône du Mac : RGBA, coins transparents, tuile pleine au milieu", (cote, genre, coin[3], centre[3]),
         (64, 6, 0, 255))
cote, genre, brut = _pixels(poche.icone(64))
verifier("l'icône de l'iPhone : le carré plein, sans coin transparent", (genre, brut[4], brut[1:4]), (6, 255, bytes(poche.ENCRE)))

# --- 5. Le bouton « Téléphone » : un faux programme tailscale -------------------------------------------------------
def faux_tailscale(script: str) -> str:
    chemin = dossier / f"tailscale-{abs(hash(script))}"
    chemin.write_text("#!/bin/sh\n" + script + "\n", encoding="utf-8")
    chemin.chmod(0o700)
    return str(chemin)


vrai_tailscale = poche.tailscale
poche.tailscale = lambda: None
verifier("sans Tailscale : il dit de l'installer", "pas installé" in poche.publier(8765).get("erreur", ""), True)
poche.tailscale = lambda: faux_tailscale('echo "Serve is not enabled: https://login.tailscale.com/f/serve?node=n1"; exit 1')
r = poche.publier(8765)
verifier("HTTPS à activer : le lien pour le faire", (r.get("lien"), "code" in r),
         ("https://login.tailscale.com/f/serve?node=n1", False))
poche.tailscale = lambda: faux_tailscale('[ "$1 $2 $3" = "serve --bg --https=443" ] && [ "$4" = "http://127.0.0.1:8765" ]')
r = poche.publier(8765)
verifier("tailscale serve (jamais funnel) : l'adresse et un code", (r.get("adresse"), len(r.get("code", ""))),
         (f"https://{HOTE}/", 6))
poche.tailscale = lambda: faux_tailscale("echo 'refusé par la règle'; exit 3")
verifier("tailscale serve refuse : il le dit", poche.publier(8765).get("erreur", "").startswith("tailscale serve a refusé"),
         True)
config.TELEPHONE = False
verifier("JERVIS_TELEPHONE=non : le bouton ne publie rien", "coupé" in poche.publier(8765).get("erreur", ""), True)
config.TELEPHONE = True
poche.tailscale = vrai_tailscale

# --- 5 bis. Ce que sa voix dit sur ton téléphone ----------------------------------------------------------------
verifier("sa réponse finie : dite telle quelle", poche.a_dire({"qui": "steve", "texte": "Il  fait\n beau.", "fini": True}),
         "Il fait beau.")
verifier("une question : et comment y répondre",
         poche.a_dire({"qui": "question", "texte": "Je réserve ?", "fini": False}),
         "Je réserve ? Réponds oui ou non à l'écran.")
verifier("tes messages, une réponse qui s'écrit, une info : rien",
         [poche.a_dire(m) for m in ({"qui": "toi", "texte": "salut", "fini": True},
                                    {"qui": "steve", "texte": "Je cher", "fini": False},
                                    {"qui": "info", "texte": "Arrêté.", "fini": True}, None)], ["", "", "", ""])
vrai_max, config.TELEPHONE_VOCAL_MAX = config.TELEPHONE_VOCAL_MAX, 60
long = poche.a_dire({"qui": "steve", "texte": "Première phrase assez longue. Deuxième phrase. " * 4, "fini": True})
verifier("une longue réponse : coupée au bout d'une phrase, et la suite à l'écran",
         (long.endswith("Deuxième phrase. La suite est à l'écran."), len(long) < 60 + 30), (True, True))
config.TELEPHONE_VOCAL_MAX = vrai_max
poche.VOCAUX = dossier / "vocaux"   # jamais dans le vrai dossier temporaire du Mac
dits: list[str] = []


async def faux_dire(texte: str, chemin: Path) -> bool:
    dits.append(texte)
    if "rate" in texte:
        return False
    chemin.write_bytes(b"\x00\x00\x00\x18ftypM4A ")
    return True
poche.DIRE = faux_dire

# --- 6. Le serveur : ce qu'un téléphone voit, et ce qu'il ne voit pas -----------------------------------------------
with socket.socket() as s:
    try:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    except OSError:
        port = None

# --- Un seul endroit à la fois : quand tu lui parles sur ton téléphone, le Mac se tait ------------------------------
coupes: list[str] = []
poche.TAIRE_LE_MAC = lambda: coupes.append("tais-toi")
poche._occupe_jusqua, poche._reponses = 0.0, 0
verifier("au repos : le Mac t'écoute", poche.au_telephone(), False)
verifier("le bouton tenu : sa voix sur le Mac s'arrête", (poche.telephone_occupe("ecoute"), poche.au_telephone(), coupes),
         (True, True, ["tais-toi"]))
verifier("… et le Mac reste sourd le temps que tu parles",
         poche._occupe_jusqua - time.monotonic() > config.TELEPHONE_PAROLE_MAX_S, True)
verifier("« fini » : le Mac se libère presque aussitôt", (poche.telephone_occupe("fini"),
                                                         poche._occupe_jusqua - time.monotonic() <= poche.FIN_S), (True, True))
poche._occupe_jusqua = 0.0
verifier("il lit sa réponse : le Mac se tait sans couper quoi que ce soit",
         (poche.telephone_occupe("lit", 12), poche.au_telephone(), coupes), (True, True, ["tais-toi"]))
verifier("une lecture ne raccourcit pas ce qui était prévu", (poche.telephone_occupe("lit", 1),
                                                             poche._occupe_jusqua - time.monotonic() > 10), (True, True))
poche._occupe_jusqua = 0.0
verifier("une durée démesurée : bornée", (poche.telephone_occupe("lit", 1e9),
                                          poche._occupe_jusqua - time.monotonic() <= poche.OCCUPE_MAX_S), (True, True))
verifier("des états inconnus ou bizarres : refusés",
         [poche.telephone_occupe(e, x) for e, x in (("dors", 0), ("lit", "abc"), ("lit", float("nan")), ("", 0))],
         [False] * 4)
poche._occupe_jusqua = 0.0
with poche.reponse_au_telephone():
    verifier("pendant qu'il te répond au téléphone, aussi longtemps que ça prend", poche.au_telephone(), True)
verifier("après sa réponse : encore le temps que le téléphone la lise",
         (poche.au_telephone(), poche._reponses, poche._occupe_jusqua - time.monotonic() <= config.TELEPHONE_APRES_S),
         (True, 0, True))
poche.telephone_occupe("fini")
config.TELEPHONE_MAC_MUET = False
coupes.clear()
verifier("JERVIS_TELEPHONE_MAC_MUET=non : comme avant", (poche.telephone_occupe("ecoute"), poche.au_telephone(), coupes),
         (True, False, []))
config.TELEPHONE_MAC_MUET = True
poche._occupe_jusqua = 0.0

journal = dossier / "jervis.log"
journal.write_text("", encoding="utf-8")
appuis: list[str] = []
etat = types.SimpleNamespace(nom="ecoute", oreilles=None)
ecran = tableau.Tableau(etat, {"pause": lambda: appuis.append("pause"), "memoire": lambda: appuis.append("memoire")},
                        journal=journal)
ecran.instantane = lambda: {"etat": "ecoute"}  # rien de ton Mac dans ce test
publies: list[int] = []
poche.publier = lambda p: publies.append(p) or {"adresse": f"https://{HOTE}/", "code": "123456"}
poche.depublier = lambda: None                 # jamais « tailscale serve off » pour de vrai
poche.TRANSCRIRE = lambda audio: "allume la lumière" if len(audio) else ""

if port is None or not ecran.demarrer(port):
    print("   (serveur non testé : impossible d'ouvrir un port ici)")
else:
    boucle = asyncio.new_event_loop()
    threading.Thread(target=boucle.run_forever, daemon=True).start()
    chat.MESSAGERIE.brancher(boucle)
    LOCAL = {"Host": f"127.0.0.1:{port}"}
    TEL = {"Host": HOTE, "X-Forwarded-For": "100.64.0.2", "Tailscale-User-Login": "moi@exemple.fr",
           "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0)"}

    def demander(methode: str, chemin: str, entetes: dict, corps: bytes = b""):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        c.request(methode, chemin, body=corps or None, headers=entetes)
        r = c.getresponse()
        donnees = r.read()
        c.close()
        return r, donnees

    r, corps = demander("GET", "/", TEL)
    page = corps.decode()
    verifier("un téléphone inconnu : la page du code, sans le jeton",
             (r.status, 'id="code-form"' in page, ecran.jeton in page), (200, True, False))
    verifier("… avec des règles strictes", "default-src 'none'" in (r.getheader("Content-Security-Policy") or ""), True)
    verifier("un téléphone inconnu ne lit rien d'autre", [demander("GET", c, TEL)[0].status for c in
                                                          ("/etat", "/pouls", "/chat", "/conversations")], [403] * 4)
    verifier("l'icône, à tout appareil de ton réseau", (demander("GET", "/icone.png", TEL)[0].getheader("Content-Type")),
             "image/png")
    verifier("par Funnel (Internet) : refusé", demander("GET", "/", {**TEL, "Tailscale-Funnel-Request": "?1"})[0].status,
             403)
    verifier("passé par le proxy avec un Host local : pas « le Mac »",
             demander("GET", "/etat", {**LOCAL, "X-Forwarded-For": "100.64.0.2"})[0].status, 403)
    verifier("une autre origine : refusée", demander("GET", "/", {**TEL, "Origin": "https://mechant.example"})[0].status,
             403)

    code = poche.nouveau_code()
    corps_code = json.dumps({"code": code}).encode()
    json_ = {"Content-Type": "application/json"}
    verifier("le code depuis le Mac : refusé", demander("POST", "/appairer", {**LOCAL, **json_}, corps_code)[0].status, 403)
    verifier("le code sans JSON : refusé", demander("POST", "/appairer", {**TEL, "Content-Type": "text/plain"},
                                                     corps_code)[0].status, 403)
    verifier("un faux code : refusé", demander("POST", "/appairer", {**TEL, **json_},
                                                json.dumps({"code": faux(code)}).encode())[0].status, 403)
    r, _ = demander("POST", "/appairer", {**TEL, **json_}, corps_code)
    biscuit = (r.getheader("Set-Cookie") or "").split(";")[0]
    verifier("le bon code : un cookie", (r.status, biscuit.startswith(poche.COOKIE + "=")), (204, True))
    verifier("l'appareil est retenu (iPhone)", json.loads(poche.FICHIER.read_text(encoding="utf-8"))[-1]["appareil"],
             "iPhone")
    MOI = {**TEL, "Cookie": biscuit}
    r, corps = demander("GET", "/", MOI)
    page = corps.decode()
    verifier("relié : le tableau de bord, en mode téléphone",
             (r.status, 'data-distant="oui"' in page, ecran.jeton in page,
              f'data-parole-max="{int(config.TELEPHONE_PAROLE_MAX_S)}"' in page), (200, True, True, True))
    verifier("sur le Mac, le même tableau n'est pas en mode téléphone",
             'data-distant="non"' in demander("GET", "/", LOCAL)[1].decode(), True)
    verifier("relié : son état", demander("GET", "/etat", MOI)[0].status, 200)
    AVEC = {**MOI, "X-Jeton": ecran.jeton}
    verifier("ses téléphones et ses réglages : devant le Mac seulement",
             [demander("GET", c, AVEC)[0].status for c in ("/telephone", "/reglages")], [403, 403])
    verifier("le bouton « Téléphone » : depuis le Mac seulement",
             (demander("POST", "/telephone", AVEC)[0].status, publies), (403, []))
    r, corps = demander("POST", "/telephone", {**LOCAL, "X-Jeton": ecran.jeton})
    verifier("… et depuis le Mac, l'adresse et le code", (r.status, json.loads(corps)["code"], publies),
             (200, "123456", [port]))
    verifier("depuis le téléphone : la pause, oui ; ouvrir sa mémoire sur l'écran du Mac, non",
             ([demander("POST", f"/action/{a}", AVEC)[0].status for a in ("pause", "memoire")], appuis),
             ([204, 403], ["pause"]))
    verifier("écrire sans le jeton : refusé", demander("POST", "/ecrire", {**MOI, **json_},
                                                       json.dumps({"texte": "salut"}).encode())[0].status, 403)
    verifier("écrire depuis le téléphone", demander("POST", "/ecrire", {**AVEC, **json_},
                                                    json.dumps({"texte": "quel temps ?"}).encode())[0].status, 200)
    r, corps = demander("POST", "/ecrire", {**AVEC, **json_}, json.dumps({"texte": "et demain ?"}).encode())
    verifier("écrire : le numéro de ta bulle (le téléphone lira la réponse qui suit)",
             chat.MESSAGERIE.message(json.loads(corps)["n"])["texte"], "et demain ?")
    reponse_n = chat.MESSAGERIE.ajouter("steve", "Il fera **beau** demain.")
    verifier("sa voix sans le jeton : refusée", demander("GET", f"/voix?n={reponse_n}", MOI)[0].status, 403)
    r, corps = demander("GET", f"/voix?n={reponse_n}", AVEC)
    verifier("sa voix : un m4a fait sur le Mac, dans la boucle de Steve",
             (r.status, r.getheader("Content-Type"), corps[4:8], dits), (200, "audio/mp4", b"ftyp",
                                                                          ["Il fera **beau** demain."]))
    verifier("redemandée : le même fichier, pas refait", (demander("GET", f"/voix?n={reponse_n}", AVEC)[0].status,
                                                           len(dits)), (200, 1))
    verifier("ta propre bulle, une bulle inconnue, un n bizarre : rien",
             [demander("GET", c, AVEC)[0].status for c in ("/voix?n=1", "/voix?n=99999", "/voix?n=abc")],
             [404, 404, 400])
    rate = chat.MESSAGERIE.ajouter("steve", "Celle-ci, sa voix la rate.")
    verifier("sa voix n'a pas pu : 404 (la page lit avec celle de l'iPhone), et pas de fichier vide",
             (demander("GET", f"/voix?n={rate}", AVEC)[0].status, sorted(f.name for f in poche.VOCAUX.iterdir()
                                                                         if f.name.startswith(f"{rate}-"))), (404, []))
    r, corps = demander("POST", "/parler", {**AVEC, "Content-Type": "audio/wav"}, wav(1.0))
    reponse = json.loads(corps)
    verifier("parler : transcrit sur le Mac, et le numéro de la bulle", (r.status, reponse["texte"], reponse["n"] > 0),
             (200, "allume la lumière", True))
    time.sleep(0.2)
    bulles = [m for m in chat.MESSAGERIE.depuis(0)["messages"] if m["qui"] == "toi"]
    verifier("ses bulles viennent du téléphone, et la parole est marquée « dite »",
             [(m.get("origine"), m.get("dit", False)) for m in bulles][-2:], [("téléphone", False), ("téléphone", True)])
    verifier("parler depuis le téléphone : le Mac ne te répondra pas en plus à voix haute", poche.au_telephone(), True)
    poche._occupe_jusqua = 0.0
    coupes.clear()
    au_tel = lambda corps, ent=AVEC: demander("POST", "/au-telephone", {**ent, **json_}, json.dumps(corps).encode())[0].status
    verifier("le téléphone t'écoute : le Mac se tait", (au_tel({"etat": "ecoute"}), poche.au_telephone(), coupes),
             (204, True, ["tais-toi"]))
    verifier("… il a lu sa réponse : le Mac se libère", (au_tel({"etat": "lit", "s": 20}), au_tel({"etat": "fini"}),
                                                        poche._occupe_jusqua - time.monotonic() <= poche.FIN_S),
             (204, 204, True))
    verifier("un état inconnu : 400", au_tel({"etat": "chante"}), 400)
    verifier("depuis le Mac ou sans le jeton : refusé", (au_tel({"etat": "ecoute"}, {**LOCAL, "X-Jeton": ecran.jeton}),
                                                       au_tel({"etat": "ecoute"}, MOI)), (403, 403))
    poche._occupe_jusqua = 0.0

    # Déverrouiller le Mac depuis ton téléphone : le mot de passe passe du corps de la requête à deverrou, c'est tout.
    from jervis import deverrou
    recus: list[tuple] = []

    async def faux_deverrou(mot_de_passe, appareil="?"):
        recus.append((mot_de_passe, appareil))
        return {"ok": True, "message": "Mac déverrouillé ✓"}
    vrai_deverrou, deverrou.deverrouiller = deverrou.deverrouiller, faux_deverrou
    dev = lambda ent: demander("POST", "/mac/deverrouiller", {**ent, **json_},
                               json.dumps({"mot_de_passe": "secret-de-test"}).encode())
    r, corps = dev(AVEC)
    verifier("déverrouiller depuis ton téléphone : le mot de passe va droit au Mac",
             (r.status, json.loads(corps), recus), (200, {"ok": True, "message": "Mac déverrouillé ✓"},
                                                    [("secret-de-test", "iPhone")]))
    recus.clear()
    verifier("… depuis le Mac, sans le jeton, ou d'un téléphone pas relié : refusé",
             ([dev(e)[0].status for e in ({**LOCAL, "X-Jeton": ecran.jeton}, MOI, {**TEL, "X-Jeton": ecran.jeton})],
              recus), ([403, 403, 403], []))
    verifier("… et le mot de passe n'est pas dans le journal", "secret-de-test" in journal.read_text(encoding="utf-8"),
             False)
    deverrou.deverrouiller = vrai_deverrou
    verifier("parler : un enregistrement illisible", demander("POST", "/parler", {**AVEC, "Content-Type": "audio/wav"},
                                                              b"pas un wav")[0].status, 400)
    verifier("parler sans le jeton : refusé", demander("POST", "/parler", {**MOI, "Content-Type": "audio/wav"},
                                                       wav(0.5))[0].status, 403)
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.putrequest("POST", "/parler", skip_host=True)
    for nom, valeur in {**AVEC, "Content-Length": str(poche.AUDIO_MAX + 1)}.items():
        c.putheader(nom, valeur)
    c.endheaders()
    verifier("parler trop longtemps : refusé sans tout lire", c.getresponse().status, 413)
    c.close()
    r, corps = demander("POST", "/telephone/oublier", {**LOCAL, "X-Jeton": ecran.jeton})
    verifier("oublier mes téléphones (depuis le Mac)", (r.status, json.loads(corps)["oublies"]), (200, 1))
    verifier("oublié : il redemande le code", 'id="code-form"' in demander("GET", "/", MOI)[1].decode(), True)
    config.TELEPHONE = False
    verifier("JERVIS_TELEPHONE=non : la page ne répond plus qu'au Mac",
             (demander("GET", "/", TEL)[0].status, demander("GET", "/", LOCAL)[0].status), (403, 200))
    config.TELEPHONE = True
    chat.MESSAGERIE.debrancher()
    verifier("Steve n'écoute plus : pas de vocal (et rien ne reste en suspens)",
             (poche.vocal(reponse_n + 100), chat.MESSAGERIE.executer(faux_dire("x", dossier / "x.m4a"), 1)), (None, None))

print(f"\n{'✅' if not echecs else '❌'} poche : {total - len(echecs)}/{total} vérifications OK", flush=True)
os._exit(0 if not echecs else 1)
