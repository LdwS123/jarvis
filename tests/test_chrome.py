"""Son navigateur : Google Chrome, ou celui qui l'a remplacé (Cra…), et le Chromium de Playwright quand Chrome n'est plus là."""
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("JERVIS_REGLAGES", "non")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jervis import attente, brain, chrome, comptes, config, instantane, outils, reperes  # noqa: E402

ok = total = 0


def verifier(nom, obtenu, attendu):
    global ok, total
    total += 1
    ok += obtenu == attendu
    print(("✅" if obtenu == attendu else "❌"), nom, "" if obtenu == attendu else f"→ {obtenu!r} ≠ {attendu!r}")


TMP = Path(tempfile.mkdtemp())
APPS, chrome.DOSSIERS, chrome.PLAYWRIGHT = TMP / "Applications", (TMP / "Applications",), TMP / "ms-playwright"
config.CHROME_APP = ""

# --- Quelle app ?
verifier("rien d'installé : Google Chrome, comme avant", chrome.app(), "Google Chrome")
(APPS / "Cra.app").mkdir(parents=True)
verifier("Chrome effacé, Cra installé : Cra", chrome.app(), "Cra")
verifier("« ouvre Chrome » ouvre Cra", instantane.reconnaitre("ouvre chrome").valeur, "Cra")
verifier("« ouvre Safari » reste Safari", instantane.reconnaitre("ouvre safari").valeur, "Safari")
(APPS / "Google Chrome.app").mkdir()
verifier("Chrome revenu : Chrome", chrome.app(), "Google Chrome")
config.CHROME_APP = "Brave Browser"
verifier("le réglage gagne", chrome.app(), "Brave Browser")
config.CHROME_APP = 'Cra" to quit\ntell application "Finder'
verifier("un nom qui casserait l'AppleScript est ignoré", chrome.app(), "Google Chrome")
config.CHROME_APP = "Cra"

# --- Les ordres au navigateur
SCRIPTS = {"outils": outils._ONGLET, "reperes": reperes._ONGLETS, "attente": attente._ONGLETS,
           "comptes": comptes._ONGLET_DEVANT, "coller": comptes._COLLER_DANS_CHROME}
adresses = {n: chrome.script(s) for n, s in SCRIPTS.items()}
verifier("tous les scripts vont à Cra, aucun à Chrome",
         [n for n, s in adresses.items() if "Google Chrome" in s or 'application "Cra"' not in s], [])
verifier("coller un mot de passe : Cra doit être devant, sur la même page, avec le bon titre",
         all(x in adresses["coller"] for x in ('if name of p is not "Cra" then return "devant"',
                                               "is not (item 1 of argv)", "does not start with titre")), True)
verifier("les onglets : sans « active tab index », que Cra n'a pas", "active tab index" in reperes._ONGLETS, False)
verifier("les onglets : lus comme avant", reperes.lire_onglets("2\nhttps://a.fr/x?jeton=1\nUn\nDeux\n"),
         {"onglet_actif": 2, "adresse": "https://a.fr/x", "onglets": ["Un", "Deux"]})
verifier("sa consigne nomme son navigateur", 'open -a "Cra"' in chrome.script(brain.CHROME), True)

# --- Le navigateur à LUI
binaires = {}
for dossier, app in (("chromium-998", "Chromium"), ("chromium-1260", "Google Chrome for Testing"),
                     ("chromium-1208", "Google Chrome for Testing")):
    b = chrome.PLAYWRIGHT / dossier / "chrome-mac-arm64" / f"{app}.app" / "Contents/MacOS" / app
    b.parent.mkdir(parents=True)
    b.write_text("x")
    binaires[dossier] = str(b)
verifier("Chrome installé : Chrome", chrome.pour_playwright(), ["--browser", "chrome"])
(APPS / "Google Chrome.app").rmdir()
verifier("Chrome effacé : le Chromium le plus récent, jamais Cra", chrome.pour_playwright(),
         ["--browser", "chromium", "--executable-path", binaires["chromium-1260"]])
serveur = outils.serveur_navigateur(isole=True)
verifier("… et ses agents aussi", serveur is None or binaires["chromium-1260"] in serveur["args"], True)
shutil.rmtree(chrome.PLAYWRIGHT)
verifier("ni l'un ni l'autre : Playwright dira ce qu'il manque", chrome.pour_playwright(), ["--browser", "chrome"])

shutil.rmtree(TMP)
print(f"\n{ok}/{total} vérifications passées")
sys.exit(ok != total)
