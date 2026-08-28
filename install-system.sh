#!/usr/bin/env bash
# Install Neon District system-wide and theme the plasmalogin login screen.
# Needs root. Everything it touches is restored by uninstall-system.sh.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # works under sudo, where $HOME is root's
V="${1:-$(cat "$ROOT/active" 2>/dev/null || echo cyan)}"
export ND_VARIANT="$V"
DIST="$ROOT/dist/$V"
ASSETS="$ROOT/assets/$V"
eval "$(ND_VARIANT="$V" python3 - "$ROOT" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import palette as p
print('ID=%s' % p.ID); print('RDN=%s' % p.RDN)
PY
)"
GREETER="/var/lib/plasmalogin/.config"

[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
[ -d "$DIST" ] || { echo "run build.sh first"; exit 1; }

say() { printf '\033[38;2;0;229;255m==>\033[0m %s\n' "$*"; }

say "installing system-wide packages"
install -Dm644 "$DIST/color-schemes/$ID.colors" "/usr/share/color-schemes/$ID.colors"

rm -rf "/usr/share/plasma/desktoptheme/$ID"
mkdir -p /usr/share/plasma/desktoptheme
cp -r "$DIST/plasma/desktoptheme/$ID" /usr/share/plasma/desktoptheme/

WP="/usr/share/wallpapers/$ID"
rm -rf "$WP"
mkdir -p "$WP/contents/images"
cp "$DIST/wallpapers/$ID/metadata.json" "$WP/"
for r in 3840x2160 2560x1440 1920x1080 1366x768 lockscreen-3840x2160; do
    cp "$ASSETS/$r.png" "$WP/contents/images/"
done
cp "$ASSETS/preview.png" "$WP/contents/screenshot.png"

LNF="/usr/share/plasma/look-and-feel/$RDN"
rm -rf "$LNF"
mkdir -p "$LNF/contents/splash/images" "$LNF/contents/previews"
cp "$DIST/plasma/look-and-feel/$RDN/metadata.json" "$LNF/"
cp "$DIST/plasma/look-and-feel/$RDN/contents/defaults" "$LNF/contents/"
cp "$DIST/plasma/look-and-feel/$RDN/contents/splash/Splash.qml" "$LNF/contents/splash/"
cp "$ASSETS/splash-1920x1080.png" "$LNF/contents/splash/images/background.png"
cp "$ASSETS/preview.png" "$LNF/contents/previews/preview.png"
cp "$ASSETS/splash-1920x1080.png" "$LNF/contents/previews/splash.png"
chmod -R a+rX /usr/share/color-schemes/$ID.colors "/usr/share/plasma/desktoptheme/$ID" "$WP" "$LNF"

# ------------------------------------------------------------- greeter -----
if [ -d "$GREETER" ]; then
    say "theming the login screen"
    STAMP=$(date +%Y%m%d-%H%M%S)
    BK="/var/lib/plasmalogin/.neon-district-backup-$STAMP"
    mkdir -p "$BK"
    for f in kdeglobals kdedefaults/kdeglobals kdedefaults/plasmarc kdedefaults/package; do
        [ -f "$GREETER/$f" ] && install -Dm644 "$GREETER/$f" "$BK/$f"
    done
    ln -sfn "$BK" /var/lib/plasmalogin/.neon-district-backup-latest

    # kdedefaults is the layer a global theme writes into
    printf '[General]\nColorScheme=%s\n\n[Icons]\nTheme=breeze-dark\n\n[KDE]\nwidgetStyle=Breeze\n' \
        "$ID" > "$GREETER/kdedefaults/kdeglobals"
    printf '[Theme]\nname=%s\n' "$ID" > "$GREETER/kdedefaults/plasmarc"
    printf '%s' "$RDN" > "$GREETER/kdedefaults/package"

    # the greeter reads live colours out of its own kdeglobals, so the scheme's
    # colour groups are merged in, replacing whatever Breeze Light left there
    python3 - "$GREETER/kdeglobals" "/usr/share/color-schemes/$ID.colors" <<'PY'
import configparser, sys

def load(path):
    cp = configparser.RawConfigParser(strict=False)
    cp.optionxform = str
    cp.read(path, encoding="utf-8")
    return cp

target, scheme = load(sys.argv[1]), load(sys.argv[2])
# drop every colour-bearing group, then take the scheme's verbatim
for sec in list(target.sections()):
    if sec.startswith(("Colors:", "ColorEffects:")) or sec == "WM":
        target.remove_section(sec)
for sec in scheme.sections():
    if sec in ("General", "KDE"):
        continue
    target.add_section(sec)
    for k, v in scheme.items(sec):
        target.set(sec, k, v)
if not target.has_section("General"):
    target.add_section("General")
target.set("General", "ColorScheme", scheme.get("General", "ColorScheme", fallback="NeonDistrict"))
target.remove_option("General", "AccentColor")
target.set("General", "accentColorFromWallpaper", "false")
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    target.write(fh, space_around_delimiters=False)
print("  merged colour scheme into greeter kdeglobals")
PY

    chown -R plasmalogin:plasmalogin "$GREETER" "$BK" 2>/dev/null || true
    echo "  login screen set to $RDN"
else
    echo "  ! /var/lib/plasmalogin not found, skipping login screen"
fi

say "done -- the login screen changes at the next logout/reboot"
