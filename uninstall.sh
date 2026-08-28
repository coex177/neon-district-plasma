#!/usr/bin/env bash
# Revert Neon District and restore the pre-install Plasma configuration.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARE="$HOME/.local/share"
CONF="$HOME/.config"
# every variant is removed, not just the active one
IDS=$(python3 -c "
import sys; sys.path.insert(0,'$ROOT')
import palette as p
print(' '.join(v['id'] for v in p.VARIANTS.values()))")
RDNS=$(python3 -c "
import sys; sys.path.insert(0,'$ROOT')
import palette as p
print(' '.join(v['rdn'] for v in p.VARIANTS.values()))")
BACKUP="$ROOT/backup/latest"

say() { printf '\033[38;2;255;45;149m==>\033[0m %s\n' "$*"; }

say "restoring pre-install config"
if [ -d "$BACKUP" ]; then
    for f in "$BACKUP"/*; do
        [ -f "$f" ] && cp -a "$f" "$CONF/$(basename "$f")" && echo "  restored $(basename "$f")"
    done
else
    echo "  ! no backup found, falling back to Breeze defaults"
fi

# Keys written into files that did not exist before the install are not covered
# by restoring the backup, so they are reset explicitly.
kwriteconfig6 --file kdeglobals --group KDE   --key widgetStyle Breeze
kwriteconfig6 --file kdeglobals --group Icons --key Theme breeze-dark
kwriteconfig6 --file ksplashrc  --group KSplash --key Theme org.kde.breeze.desktop
kwriteconfig6 --file konsolerc  --group "Desktop Entry" --key DefaultProfile ""
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto true
for v in 3.0 4.0; do
    d="$CONF/gtk-$v"
    [ -d "$d" ] || continue
    kwriteconfig6 --file "$d/settings.ini" --group Settings \
        --key gtk-icon-theme-name breeze-dark
    rm -f "$d/neon-district.css"
    [ -f "$d/gtk.css" ] && sed -i '/neon-district.css/d' "$d/gtk.css"
done
gsettings set org.gnome.desktop.interface icon-theme breeze-dark 2>/dev/null || true
command -v flatpak >/dev/null 2>&1 && \
    flatpak override --user --nofilesystem=xdg-config/gtk-3.0 \
                            --nofilesystem=xdg-config/gtk-4.0 >/dev/null 2>&1 || true
[ -f "$CONF/Kvantum/kvantum.kvconfig" ] && rm -f "$CONF/Kvantum/kvantum.kvconfig"

say "removing installed packages"
for ID in $IDS; do
    rm -rf "$SHARE/color-schemes/$ID.colors" \
           "$SHARE/plasma/desktoptheme/$ID" \
           "$SHARE/Kvantum/$ID" \
           "$CONF/Kvantum/$ID" \
           "$SHARE/icons/$ID" \
           "$SHARE/wallpapers/$ID" \
           "$SHARE/konsole/$ID.colorscheme" \
           "$SHARE/konsole/$ID.profile"
done
for RDN in $RDNS; do rm -rf "$SHARE/plasma/look-and-feel/$RDN"; done
rm -f "$ROOT/active"

say "applying Breeze Dark"
plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true
plasma-apply-desktoptheme default   >/dev/null 2>&1 || true
qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
systemctl --user restart plasma-plasmashell.service 2>/dev/null || true

say "done -- log out and back in to clear the splash and Qt style"
echo
echo "  Fonts and packages installed alongside the theme were left in place:"
echo "    sudo dnf remove kvantum kvantum-qt6 jetbrains-mono-fonts ndiscover-exo-2-fonts cascadia-mono-nf-fonts"
