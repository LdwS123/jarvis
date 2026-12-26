"""Quel est SON navigateur ? Google Chrome, ou un autre bâti dessus (Cra, Brave, Edge), qui répond aux mêmes ordres.

Le code du Mac lui parle par AppleScript, et tout était écrit pour « Google Chrome ». Le jour où Chrome est effacé,
Steve ne voyait plus ses onglets, et son propre navigateur (Playwright) ne démarrait plus, chez lui comme chez ses
agents. Ici : le nom de l'app installée, et le Chromium de Playwright, déjà sur le disque, quand Chrome n'est plus là.
"""
import re
from pathlib import Path

from . import config

DOSSIERS = (Path("/Applications"), Path.home() / "Applications")
# Dans l'ordre : le premier installé est le sien, sauf réglage (JERVIS_CHROME_APP).
CONNUS = ("Google Chrome", "Cra", "Brave Browser", "Microsoft Edge")
_NOM_SUR = re.compile(r"[\w][\w .-]{0,40}")   # ce nom entre dans un AppleScript : ni guillemet ni retour à la ligne
PLAYWRIGHT = Path.home() / "Library/Caches/ms-playwright"


def installee(app: str) -> bool:
    return any((d / f"{app}.app").is_dir() for d in DOSSIERS)


def app() -> str:
    """Le nom de son navigateur (« Google Chrome », « Cra »…). Relu à chaque fois : il peut en changer."""
    if config.CHROME_APP and _NOM_SUR.fullmatch(config.CHROME_APP):
        return config.CHROME_APP
    return next((a for a in CONNUS if installee(a)), CONNUS[0])


def nom() -> str:
    """Comme on le dit à voix haute : « Chrome », « Cra », « Brave Browser »…"""
    return app().removeprefix("Google ")


def script(texte: str) -> str:
    """Un AppleScript (ou une consigne) écrit pour Google Chrome, adressé à son navigateur."""
    return texte.replace("Google Chrome", app())


def _revision(binaire: Path) -> int:
    dossier = next((p for p in binaire.relative_to(PLAYWRIGHT).parts if p.startswith("chromium-")), "")
    return int(dossier.removeprefix("chromium-")) if dossier.removeprefix("chromium-").isdigit() else -1


def pour_playwright() -> list[str]:
    """Le navigateur à LUI : Google Chrome s'il est installé, sinon le Chromium le plus récent que Playwright a déjà
    téléchargé. Jamais celui de l'utilisateur (Cra…) : ses onglets et son profil restent à part."""
    if not installee("Google Chrome"):
        trouves = [p for p in PLAYWRIGHT.glob("chromium-*/chrome-mac*/*.app/Contents/MacOS/*") if p.is_file()]
        if trouves:
            return ["--browser", "chromium", "--executable-path", str(max(trouves, key=_revision))]
    return ["--browser", "chrome"]
