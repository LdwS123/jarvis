#!/bin/zsh
# Fabrique l'app du tableau de bord (Steve.app, ou le nom que tu lui as donné) et la range dans /Applications :
# elle est alors dans le Launchpad, Spotlight (⌘Espace « Steve ») et peut rester dans le Dock.
# Appelé par installer.command ; se relance seul quand tu veux : zsh outils/construire_steve.sh
#   JERVIS_APP_DOSSIER=~/Applications zsh outils/construire_steve.sh  → la range ailleurs
set -euo pipefail
cd "$(dirname "$0")/.."
DOSSIER="$PWD"
ID="local.jervis.steve"

command -v swiftc >/dev/null || { echo "   (pas de swiftc : installe les outils de développement avec « xcode-select --install », puis relance)"; exit 0; }
[[ -x .venv/bin/python ]] || { echo "❌ Pas de .venv ici : installe d'abord Jervis (voir README)."; exit 1; }

# Son nom et son port, tels que tu les as réglés (reglages.json, variables JERVIS_…).
NOM="$(.venv/bin/python -c 'from jervis import config; print(config.PRENOM)' 2>/dev/null || echo Steve)"
PORT="$(.venv/bin/python -c 'from jervis import config; print(config.TABLEAU_PORT)' 2>/dev/null || echo 8765)"
NOM="${NOM//[\/:]/-}"   # un nom de fichier possible
[[ -n "$NOM" ]] || NOM="Steve"

TRAVAIL="$(mktemp -d "${TMPDIR:-/tmp}/steve-app.XXXXXX")"
trap 'rm -r "$TRAVAIL" 2>/dev/null || true' EXIT
APP="$TRAVAIL/$NOM.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

swiftc -O -target "$(uname -m)-apple-macos13.0" -framework AppKit -framework WebKit \
  -o "$APP/Contents/MacOS/Steve" outils/steve_app.swift

# Son icône : sa marque (le « j » et son voyant) sur la tuile arrondie de macOS, à toutes les tailles qu'il demande.
ICONES="$TRAVAIL/AppIcon.iconset"
mkdir -p "$ICONES"
.venv/bin/python -c 'import sys; from jervis import poche; open(sys.argv[1], "wb").write(poche.icone(1024, mac=True))' "$TRAVAIL/icone.png"
for cote in 16 32 128 256 512; do
  sips -z $cote $cote "$TRAVAIL/icone.png" --out "$ICONES/icon_${cote}x${cote}.png" >/dev/null
  sips -z $((cote * 2)) $((cote * 2)) "$TRAVAIL/icone.png" --out "$ICONES/icon_${cote}x${cote}@2x.png" >/dev/null
done
iconutil -c icns "$ICONES" -o "$APP/Contents/Resources/AppIcon.icns"

NOM_XML="$(print -r -- "$NOM" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g')"
DOSSIER_XML="$(print -r -- "$DOSSIER" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g')"
cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key><string>$NOM_XML</string>
  <key>CFBundleDisplayName</key><string>$NOM_XML</string>
  <key>CFBundleIdentifier</key><string>$ID</string>
  <key>CFBundleExecutable</key><string>Steve</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleDevelopmentRegion</key><string>fr</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>LSApplicationCategoryType</key><string>public.app-category.productivity</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSAppTransportSecurity</key><dict><key>NSAllowsLocalNetworking</key><true/></dict>
  <key>JervisPort</key><string>$PORT</string>
  <key>JervisDossier</key><string>$DOSSIER_XML</string>
</dict>
</plist>
PLIST

codesign --force --sign - "$APP" >/dev/null 2>&1 || echo "   (signature ad hoc impossible, pas grave)"

# Où la ranger : /Applications, sauf si une autre app (pas la nôtre) y porte déjà ce nom.
CIBLE_DOSSIER="${JERVIS_APP_DOSSIER:-/Applications}"
est_la_notre() { [[ "$(defaults read "$1/Contents/Info" CFBundleIdentifier 2>/dev/null)" == "$ID" ]]; }
if [[ -e "$CIBLE_DOSSIER/$NOM.app" ]] && ! est_la_notre "$CIBLE_DOSSIER/$NOM.app" || [[ ! -w "$CIBLE_DOSSIER" ]]; then
  CIBLE_DOSSIER="$HOME/Applications"
fi
mkdir -p "$CIBLE_DOSSIER"
CIBLE="$CIBLE_DOSSIER/$NOM.app"
if [[ -e "$CIBLE" ]] && ! est_la_notre "$CIBLE"; then
  echo "❌ $CIBLE existe déjà et n'est pas la nôtre : je n'y touche pas. (JERVIS_APP_DOSSIER=… pour la ranger ailleurs.)"
  exit 1
fi
# L'ancienne version (la nôtre, vérifiée ci-dessus) part à la corbeille plutôt que d'être effacée.
if [[ -e "$CIBLE" ]]; then
  mv "$CIBLE" "$HOME/.Trash/$NOM $(date +%Y%m%d-%H%M%S).app" 2>/dev/null || rm -r "$CIBLE"
fi
ditto "$APP" "$CIBLE"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$CIBLE" >/dev/null 2>&1 || true
echo "✅ $CIBLE fabriquée : ⌘Espace « $NOM », ou garde-la dans le Dock."
