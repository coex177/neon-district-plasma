#!/usr/bin/env bash
# Remove the system-wide install and restore the stock login screen.
set -euo pipefail
ID="NeonDistrict"
RDN="com.coex.neondistrict"
GREETER="/var/lib/plasmalogin/.config"
BK="/var/lib/plasmalogin/.neon-district-backup-latest"

[ "$(id -u)" -eq 0 ] || { echo "run with sudo"; exit 1; }
say() { printf '\033[38;2;255;45;149m==>\033[0m %s\n' "$*"; }

if [ -d "$BK" ]; then
    say "restoring login screen config"
    for f in kdeglobals kdedefaults/kdeglobals kdedefaults/plasmarc kdedefaults/package; do
        [ -f "$BK/$f" ] && install -Dm644 "$BK/$f" "$GREETER/$f" && echo "  restored $f"
    done
    chown -R plasmalogin:plasmalogin "$GREETER" 2>/dev/null || true
else
    echo "  ! no login screen backup found; set it in System Settings > Login Screen"
fi

say "removing system-wide packages"
rm -rf "/usr/share/color-schemes/$ID.colors" \
       "/usr/share/plasma/desktoptheme/$ID" \
       "/usr/share/plasma/look-and-feel/$RDN" \
       "/usr/share/wallpapers/$ID"
say "done"
