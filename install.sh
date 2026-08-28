#!/usr/bin/env bash
# Install and apply one Neon District variant.
#   ./install.sh          install the active variant
#   ./install.sh ember    install and switch to a specific variant
# Variants coexist: each ships its own colour scheme, Plasma style, Kvantum
# theme, icon set and wallpaper under a distinct id, so installing one never
# removes another. Only the applied settings change.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
V="${1:-$(cat "$ROOT/active" 2>/dev/null || echo cyan)}"
export ND_VARIANT="$V"
export ND_ROOT="$ROOT"

DIST="$ROOT/dist/$V"
ASSETS="$ROOT/assets/$V"
SHARE="$HOME/.local/share"
CONF="$HOME/.config"
eval "$(python3 - <<'PY'
import os, sys
sys.path.insert(0, os.environ["ND_ROOT"])
import palette as p
print('ID=%s' % p.ID); print('RDN=%s' % p.RDN); print('THEME_NAME="%s"' % p.NAME)
print('ACCENT="%s"' % p.rgb(p.PRIMARY))
PY
)"
LNF="$SHARE/plasma/look-and-feel/$RDN"

[ -d "$DIST" ] || { echo "variant '$V' not built -- run ./build.sh $V"; exit 1; }

say() { printf '\033[38;2;0;229;255m==>\033[0m %s\n' "$*"; }
say "installing $THEME_NAME ($V)"

# ---------------------------------------------------------------- files ----
say "installing packages"
install -Dm644 "$DIST/color-schemes/$ID.colors" "$SHARE/color-schemes/$ID.colors"

rm -rf "$SHARE/plasma/desktoptheme/$ID"
mkdir -p "$SHARE/plasma/desktoptheme"
cp -r "$DIST/plasma/desktoptheme/$ID" "$SHARE/plasma/desktoptheme/"

mkdir -p "$SHARE/konsole"
cp "$DIST/konsole/$ID.colorscheme" "$DIST/konsole/$ID.profile" "$SHARE/konsole/"

# Kvantum resolves user themes under $XDG_CONFIG_HOME/Kvantum, not the data
# dir; installing only to ~/.local/share silently falls back to its grey
# built-in theme.
rm -rf "$CONF/Kvantum/$ID" "$SHARE/Kvantum/$ID"
mkdir -p "$CONF/Kvantum" "$SHARE/Kvantum"
cp -r "$DIST/Kvantum/$ID" "$CONF/Kvantum/"
cp -r "$DIST/Kvantum/$ID" "$SHARE/Kvantum/"

rm -rf "$SHARE/icons/$ID"
mkdir -p "$SHARE/icons"
cp -a "$DIST/icons/$ID" "$SHARE/icons/"
gtk-update-icon-cache -q -f -t "$SHARE/icons/$ID" 2>/dev/null || true

# wallpaper package (also mirrored system-wide so the login greeter can read it)
WP="$SHARE/wallpapers/$ID"
rm -rf "$WP"
mkdir -p "$WP/contents/images"
cp "$DIST/wallpapers/$ID/metadata.json" "$WP/"
for r in 3840x2160 2560x1440 1920x1080 1366x768; do
    cp "$ASSETS/$r.png" "$WP/contents/images/"
done
cp "$ASSETS/preview.png" "$WP/contents/screenshot.png"
cp "$ASSETS/lockscreen-3840x2160.png" "$WP/contents/images/"

# global theme + splash
rm -rf "$LNF"
mkdir -p "$LNF/contents/splash/images" "$LNF/contents/previews"
cp "$DIST/plasma/look-and-feel/$RDN/metadata.json" "$LNF/"
cp "$DIST/plasma/look-and-feel/$RDN/contents/defaults" "$LNF/contents/"
cp "$DIST/plasma/look-and-feel/$RDN/contents/splash/Splash.qml" "$LNF/contents/splash/"
cp "$ASSETS/splash-1920x1080.png" "$LNF/contents/splash/images/background.png"
cp "$ASSETS/preview.png" "$LNF/contents/previews/preview.png"
cp "$ASSETS/splash-1920x1080.png" "$LNF/contents/previews/splash.png"

# ------------------------------------------------------------- settings ----
say "writing settings"
FONT_UI="Exo 2,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
FONT_TITLE="Exo 2,10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
FONT_SMALL="Exo 2,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
FONT_MONO="JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"

kw() { kwriteconfig6 "$@"; }

kw --file kdeglobals --group General --key font          "$FONT_UI"
kw --file kdeglobals --group General --key menuFont      "$FONT_UI"
kw --file kdeglobals --group General --key toolBarFont   "$FONT_UI"
kw --file kdeglobals --group General --key smallestReadableFont "$FONT_SMALL"
kw --file kdeglobals --group General --key fixed         "$FONT_MONO"
kw --file kdeglobals --group WM      --key activeFont    "$FONT_TITLE"

kw --file kdeglobals --group KDE   --key widgetStyle kvantum
kw --file kdeglobals --group Icons --key Theme "$ID"

# Kvantum needs to be told which of its themes to use
mkdir -p "$CONF/Kvantum"
kw --file "$CONF/Kvantum/kvantum.kvconfig" --group General --key theme "$ID"

# window decoration: a hairline border so the neon frame colour reads as an
# outline around the focused window instead of a slab
kw --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kw --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
kw --file kwinrc --group org.kde.kdecoration2 --key BorderSize Tiny
kw --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
kw --file breezerc --group Windeco --key DrawBackgroundGradient false
kw --file breezerc --group Common  --key OutlineCloseButton true

kw --file kwinrc --group Plugins --key blurEnabled true
kw --file kwinrc --group Plugins --key contrastEnabled true
kw --file kwinrc --group Effect-blur --key BlurStrength 12
kw --file kwinrc --group Effect-blur --key NoiseStrength 4

kw --file ksplashrc --group KSplash --key Theme "$RDN"
kw --file ksplashrc --group KSplash --key Engine KSplashQML

kw --file kscreenlockerrc --group Greeter --group Wallpaper \
   --group org.kde.image --group General --key Image \
   "file://$WP/contents/images/lockscreen-3840x2160.png"

kw --file konsolerc --group "Desktop Entry" --key DefaultProfile "$ID.profile"

# GTK apps follow kdeglobals colours through breeze-gtk; the icon theme and
# font have to be set explicitly
for v in 3.0 4.0; do
    d="$CONF/gtk-$v"
    [ -d "$d" ] || continue
    kw --file "$d/settings.ini" --group Settings --key gtk-icon-theme-name "$ID"
    kw --file "$d/settings.ini" --group Settings --key gtk-font-name "Exo 2,  10"

    # Kvantum cannot reach GTK, so the selection shape is re-created in CSS.
    cp "$DIST/gtk/neon-district.css" "$d/neon-district.css"
    # kde-gtk-config rewrites gtk.css whenever the colour scheme changes, which
    # drops the import -- re-add it every install. Both @import lines stay
    # adjacent at the top of the file, which GTK's parser requires.
    if ! grep -q "neon-district.css" "$d/gtk.css" 2>/dev/null; then
        printf '\n@import "neon-district.css";\n' >> "$d/gtk.css"
    fi
done

# GTK3 has a theme name; GTK4 takes it from gsettings via the portal
kw --file "$CONF/gtk-3.0/settings.ini" --group Settings --key gtk-theme-name Breeze
gsettings set org.gnome.desktop.interface gtk-theme Breeze 2>/dev/null || true
gsettings set org.gnome.desktop.interface icon-theme "$ID" 2>/dev/null || true
gsettings set org.gnome.desktop.interface color-scheme prefer-dark 2>/dev/null || true

# Flatpak apps are sandboxed and cannot see the host GTK config unless told to
if command -v flatpak >/dev/null 2>&1; then
    flatpak override --user --filesystem=xdg-config/gtk-3.0:ro \
                            --filesystem=xdg-config/gtk-4.0:ro >/dev/null 2>&1 \
        && echo "  flatpak apps granted read access to the GTK config" || true
fi

# --------------------------------------------------------------- apply -----
say "applying"
# plasma-apply-colorscheme refuses to reapply a scheme that is already active,
# which would silently skip an edited .colors file -- bounce via another scheme
if [ "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)" = "$ID" ]; then
    plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true
fi
plasma-apply-colorscheme "$ID" >/dev/null 2>&1 || echo "  ! colour scheme apply failed"
plasma-apply-desktoptheme "$ID" >/dev/null 2>&1 || echo "  ! plasma style apply failed"
plasma-apply-wallpaperimage "$WP/contents/images/3840x2160.png" >/dev/null 2>&1 \
    || echo "  ! wallpaper apply failed"

# No explicit AccentColor. Plasma treats one as an override and rewrites the
# whole Selection group from it -- which produced a highlight that disagreed
# with Kvantum's and forced black text. Without it the scheme's own
# DecorationFocus/Hover (neon cyan and magenta) and Selection colours are used
# verbatim, so Plasma and Qt apps highlight identically.
kw --file kdeglobals --group General --key AccentColor --delete
kw --file kdeglobals --group General --key LastUsedCustomAccentColor --delete
kw --file kdeglobals --group General --key accentColorFromWallpaper false

qdbus-qt6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

# Panel opacity lives in plasmashell's own config, which it rewrites on exit --
# so it has to be stopped before the key is written, not after.
say "restarting plasmashell"
systemctl --user stop plasma-plasmashell.service 2>/dev/null || killall plasmashell 2>/dev/null || true
sleep 2
PANEL=$(grep -B6 "^plugin=org.kde.panel$" "$CONF/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null \
        | grep -oE "^\[Containments\]\[[0-9]+\]" | tail -1 | grep -oE "[0-9]+" || true)
if [ -n "$PANEL" ]; then
    kw --file plasma-org.kde.plasma.desktop-appletsrc \
       --group Containments --group "$PANEL" --group General --key panelOpacity 2
    echo "  panel $PANEL set to translucent"
fi
systemctl --user start plasma-plasmashell.service 2>/dev/null \
    || (setsid plasmashell >/dev/null 2>&1 &)

printf '%s' "$V" > "$ROOT/active"

say "done"
echo
echo "  Global theme installed as \"$THEME_NAME\" (System Settings > Colors / Global Theme)."
echo "  Log out and back in for the splash screen, login screen and Qt style to fully apply."
