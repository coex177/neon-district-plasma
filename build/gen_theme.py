#!/usr/bin/env python3
"""Emit the KDE-side theme packages from the shared palette."""
import json, os, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from palette import *   # noqa

SHARE = os.path.expanduser("~/.local/share")
OUT = os.path.join(ROOT, "dist", VARIANT)
# Clear only what this generator owns. gen_kvantum.py and gen_icons.py write
# into the same dist tree, and wiping all of it here would silently delete
# their output whenever this script is re-run on its own.
for own in ("color-schemes", "konsole", "wallpapers",
            os.path.join("plasma", "desktoptheme", ID),
            os.path.join("plasma", "look-and-feel", RDN)):
    shutil.rmtree(os.path.join(OUT, own), ignore_errors=True)


def w(relpath, text):
    p = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)
    return p


AUTHOR = {"Name": "Neon District", "Email": "66715708+coex177@users.noreply.github.com"}

# ---------------------------------------------------------------------------
# 1. colour scheme
# ---------------------------------------------------------------------------
def group(bg, fg, alt=None, *, hover=MAGENTA, focus=CYAN):
    return {
        "BackgroundNormal": bg,
        "BackgroundAlternate": alt or SURFACE_2,
        "ForegroundNormal": fg,
        "ForegroundInactive": TEXT_DIM,
        "ForegroundActive": CYAN,
        "ForegroundLink": CYAN,
        "ForegroundVisited": VIOLET,
        "ForegroundNegative": RED,
        "ForegroundNeutral": AMBER,
        "ForegroundPositive": ACID,
        "DecorationFocus": focus,
        "DecorationHover": hover,
    }


GROUPS = {
    "Colors:Window":        group(BASE, TEXT, SURFACE),
    "Colors:View":          group(ABYSS, TEXT, "#0A0D16"),
    "Colors:Button":        group(SURFACE, TEXT, SURFACE_2),
    "Colors:Selection":     group(SEL_BG, SEL_FG, CYAN_DEEP,
                                  hover=SEL_HOVER, focus=CYAN),
    "Colors:Tooltip":       group(SURFACE_2, TEXT, SURFACE),
    "Colors:Complementary": group(ABYSS, TEXT, SURFACE),
    "Colors:Header":        group(HEADER, TEXT, SURFACE),
    "Colors:Header][Inactive": group(BASE, TEXT_DIM, SURFACE),
}
# on the dark selection plate the neon stays the signal, so the semantic
# foregrounds keep their own hues rather than being forced toward white
GROUPS["Colors:Selection"]["ForegroundInactive"] = SEL_FG_DIM
GROUPS["Colors:Selection"]["ForegroundActive"] = SEL_FG

# Note: Breeze draws the titlebar from the Window group, not from [WM] or
# Header -- measured, not assumed. The [WM] entries below are still emitted
# because other decorations and some apps do read them.
GROUPS["Colors:Header][Inactive"]["ForegroundNormal"] = TEXT_FAINT

lines = []
for name, vals in GROUPS.items():
    lines.append("[%s]" % name)
    for k in sorted(vals):
        lines.append("%s=%s" % (k, rgb(vals[k])))
    lines.append("")

lines += [
    "[ColorEffects:Disabled]",
    "Color=" + rgb(SURFACE),
    "ColorAmount=0", "ColorEffect=0",
    "ContrastAmount=0.55", "ContrastEffect=1",
    "IntensityAmount=-0.2", "IntensityEffect=2", "",
    "[ColorEffects:Inactive]",
    "ChangeSelectionColor=true",
    "Color=" + rgb(TEXT_FAINT),
    "ColorAmount=0.05", "ColorEffect=2",
    "ContrastAmount=0.1", "ContrastEffect=2",
    "Enable=false",
    "IntensityAmount=0", "IntensityEffect=0", "",
    "[General]",
    "ColorScheme=" + NAME,
    "Name=" + NAME,
    "accentActiveTitlebar=false",
    "shadeSortColumn=true", "",
    "[KDE]",
    "contrast=4", "",
    # A neon frame on the focused window only -- the single strongest signal
    # of which window has focus, and the detail that ties the desktop to the
    # wallpaper.
    "[WM]",
    "activeBackground=" + rgb(HEADER),
    "activeBlend=" + rgb(CYAN),
    "activeForeground=" + rgb(CYAN),
    "inactiveBackground=" + rgb(BASE),
    "inactiveBlend=" + rgb(TEXT_FAINT),
    "inactiveForeground=" + rgb(TEXT_FAINT),
    "frame=" + rgb(CYAN),
    "inactiveFrame=" + rgb(BORDER),
    "",
]
scheme = "\n".join(lines)
w("color-schemes/%s.colors" % ID, scheme)

# ---------------------------------------------------------------------------
# 2. Plasma style (colours only; geometry falls back to Breeze)
# ---------------------------------------------------------------------------
w("plasma/desktoptheme/%s/metadata.json" % ID, json.dumps({
    "KPlugin": {
        "Id": ID, "Name": NAME, "Authors": [AUTHOR],
        "Description": "Neon-noir Plasma style: near-black surfaces, cyan primary, magenta secondary.",
        "License": "CC-BY-SA-4.0", "Version": "1.0",
    },
    "KPackageStructure": "Plasma/Theme",
    "X-Plasma-API": "5.0",
}, indent=4) + "\n")

plasma_colors = []
for name in ("Colors:Window", "Colors:View", "Colors:Button", "Colors:Selection",
             "Colors:Tooltip", "Colors:Complementary", "Colors:Header"):
    plasma_colors.append("[%s]" % name)
    for k in sorted(GROUPS[name]):
        plasma_colors.append("%s=%s" % (k, rgb(GROUPS[name][k])))
    plasma_colors.append("")
w("plasma/desktoptheme/%s/colors" % ID, "\n".join(plasma_colors))

# ---------------------------------------------------------------------------
# 3. Konsole
# ---------------------------------------------------------------------------
ANSI = [
    ("Color0", "#12151F", "#2A3142"),   # black
    ("Color1", RED,       "#FF6B85"),   # red
    ("Color2", ACID,      "#5FFFC0"),   # green
    ("Color3", AMBER,     "#FFD166"),   # yellow
    ("Color4", "#2E9BFF", "#6FC0FF"),   # blue
    ("Color5", MAGENTA,   "#FF6FB8"),   # magenta
    ("Color6", CYAN,      "#6FF3FF"),   # cyan
    ("Color7", "#C7D5E5", "#F2F9FF"),   # white
]
k = ["[Background]", "Color=" + rgb(ABYSS), "",
     "[BackgroundIntense]", "Color=" + rgb(BASE), "",
     "[BackgroundFaint]", "Color=" + rgb(ABYSS), "",
     "[Foreground]", "Color=" + rgb(TEXT), "Bold=false", "",
     "[ForegroundIntense]", "Color=" + rgb("#F2F9FF"), "",
     "[ForegroundFaint]", "Color=" + rgb(TEXT_DIM), ""]
for name, normal, intense in ANSI:
    k += ["[%s]" % name, "Color=" + rgb(normal), ""]
    k += ["[%sIntense]" % name, "Color=" + rgb(intense), ""]
    k += ["[%sFaint]" % name, "Color=" + rgb(mix(normal, ABYSS, 0.4)), ""]
k += ["[General]",
      "Blur=true",
      "ColorRandomization=false",
      "Description=" + NAME,
      "Opacity=0.88",
      "Wallpaper=", ""]
w("konsole/%s.colorscheme" % ID, "\n".join(k))

w("konsole/%s.profile" % ID, "\n".join([
    "[Appearance]",
    "ColorScheme=" + ID,
    "Font=JetBrains Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1",
    "UseFontLineChararacters=true",
    "",
    "[Cursor Options]",
    "CursorShape=0",
    "CustomCursorColor=" + rgb(CYAN),
    "UseCustomCursorColor=true",
    "",
    "[General]",
    "Name=" + NAME,
    "Parent=FALLBACK/",
    "TerminalMargin=10",
    "TerminalCenter=false",
    "",
    "[Scrolling]",
    "HistoryMode=2",
    "ScrollBarPosition=2",
    "",
    "[Terminal Features]",
    "BlinkingCursorEnabled=true",
    "",
]))

# ---------------------------------------------------------------------------
# 3b. GTK overlay
# ---------------------------------------------------------------------------
# Kvantum is Qt-only, so GTK apps get the palette (via breeze-gtk reading
# kdeglobals) but not the selection *shape*. This re-creates the dark plate and
# neon left edge in GTK CSS. GTK3 uses menu/menuitem; GTK4 rebuilt menus on
# popovers, so both selector families are listed -- a node name that does not
# exist in one toolkit version simply never matches.
GTK_CSS = """/* Neon District -- GTK overlay.
 * Generated by build/gen_theme.py -- do not edit.
 *
 * Two things to fix here. First, Breeze-gtk styles a hovered menubar item as
 *     background-color: @theme_button_decoration_focus_breeze;
 *     color:            @theme_button_foreground_active_breeze;
 * and in this scheme both of those resolve to the accent, so the label goes
 * invisible against its own background. Second, Kvantum is Qt-only, so GTK
 * never got the selection *shape*. Both are handled by restating the rule with
 * the dark plate, the neon left edge and neon text.
 *
 * This file is loaded as the user stylesheet, which outranks the theme.
 */

/* --- hovered / highlighted menu entries ------------------------------- */
/* GTK3 */
menu menuitem:hover,       .menu menuitem:hover,
menu menuitem:focus,       .menu menuitem:focus,
menubar > menuitem:hover,  .menubar > menuitem:hover,
/* GTK4 */
popover modelbutton:hover, popover.background modelbutton:hover,
popover.menu modelbutton:hover,
popovermenubar > item:hover,
menubar > item:hover,      .menubar > item:hover {
    background-color: %(sel_bg)s;
    color: %(sel_fg)s;
    /* Breeze draws a 1px accent ring here; the left edge replaces it */
    border: 1px solid transparent;
    box-shadow: inset 3px 0 0 0 %(sel_edge)s;
}

/* shortcut text and submenu arrows on the plate */
menu menuitem:hover accelerator,
popover modelbutton:hover accelerator,
popover.menu modelbutton:hover accelerator {
    color: %(sel_fg_dim)s;
}
menu menuitem:hover arrow,
popover modelbutton:hover arrow {
    color: %(sel_fg)s;
}

/* hovering an already-selected row must not fall back to the raw accent */
menu menuitem:hover:selected,
popover modelbutton:hover:selected {
    background-color: %(sel_hover)s;
    color: %(sel_fg)s;
}

/* --- list and tree selections, to match Qt item views ------------------ */
treeview.view:selected,
treeview.view:selected:focus,
treeview.view:selected:hover,
list > row:selected,
row:selected {
    background-color: %(sel_bg)s;
    color: %(sel_fg)s;
}
""" % {"sel_bg": SEL_BG, "sel_fg": SEL_FG, "sel_edge": SEL_EDGE,
       "sel_fg_dim": SEL_FG_DIM, "sel_hover": SEL_HOVER}
w("gtk/neon-district.css", GTK_CSS)

# ---------------------------------------------------------------------------
# 4. wallpaper package
# ---------------------------------------------------------------------------
w("wallpapers/%s/metadata.json" % ID, json.dumps({
    "KPlugin": {
        "Id": ID, "Name": NAME, "Authors": [AUTHOR],
        "Description": "Neon-noir skyline under an occluded orbital body.",
        "License": "CC-BY-SA-4.0", "Version": "1.0",
    },
    "KPackageStructure": "Wallpaper/Images",
}, indent=4) + "\n")

# ---------------------------------------------------------------------------
# 5. Global Theme (look-and-feel) with a custom splash
# ---------------------------------------------------------------------------
LNF = "plasma/look-and-feel/%s" % RDN
w(LNF + "/metadata.json", json.dumps({
    "KPlugin": {
        "Id": RDN, "Name": NAME, "Authors": [AUTHOR],
        "Description": "Neon-noir global theme: colours, Plasma style, splash and wallpaper.",
        "License": "CC-BY-SA-4.0", "Version": "1.0",
        "Category": "Look and Feel",
    },
    "KPackageStructure": "Plasma/LookAndFeel",
    "X-Plasma-APIVersion": "2",
}, indent=4) + "\n")

# The login greeter runs as its own unprivileged user and cannot read
# anything under a home directory, so the package points at the system
# copy of the wallpaper. install-system.sh puts it there.
WALL = "/usr/share/wallpapers/%s/contents/images/3840x2160.png" % ID
w(LNF + "/contents/defaults", "\n".join([
    "[kdeglobals][General]",
    "ColorScheme=" + ID,
    # deliberately no AccentColor -- see install.sh
    "accentColorFromWallpaper=false",
    "",
    "[kdeglobals][KDE]",
    "widgetStyle=kvantum",
    "",
    "[kdeglobals][Icons]",
    "Theme=" + ID,
    "",
    "[plasmarc][Theme]",
    "name=" + ID,
    "",
    "[kwinrc][org.kde.kdecoration2]",
    "library=org.kde.breeze",
    "theme=Breeze",
    "",
    "[ksplashrc][KSplash]",
    "Theme=" + RDN,
    "Engine=KSplashQML",
    "",
    "[kcminputrc][Mouse]",
    "cursorTheme=breeze_cursors",
    "",
    "[Wallpaper]",
    "Image=" + WALL,
    "",
]))

SPLASH = """import QtQuick

// Plasma drives `stage` from 0 to 6 as the session comes up; the meter and the
// status word are bound to it so the splash reports real progress rather than
// running a fixed-length animation.
Rectangle {
    id: root
    color: "%(abyss)s"

    property int stage

    readonly property var stageNames: [
        "INITIALISING", "INITIALISING", "LOADING CORE", "MOUNTING SERVICES",
        "STARTING SHELL", "RESTORING SESSION", "READY"
    ]

    Image {
        anchors.fill: parent
        source: "images/background.png"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false
        opacity: 0.9
    }

    // vignette keeps the wordmark readable over the brighter skyline
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#00000000" }
            GradientStop { position: 0.65; color: "#66000000" }
            GradientStop { position: 1.0; color: "#CC000000" }
        }
    }

    Column {
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -parent.height * 0.06
        spacing: units

        property real units: root.height * 0.018

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "NEON DISTRICT"
            color: "%(cyan)s"
            font.family: "Exo 2"
            font.pointSize: Math.round(root.height * 0.030)
            font.weight: Font.Light
            font.letterSpacing: root.height * 0.012
            renderType: Text.NativeRendering
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.stageNames[Math.min(root.stage, 6)]
            color: "%(dim)s"
            font.family: "JetBrains Mono"
            font.pointSize: Math.round(root.height * 0.0095)
            font.letterSpacing: root.height * 0.004
            renderType: Text.NativeRendering
            opacity: 0.85
            Behavior on opacity { NumberAnimation { duration: 180 } }
        }
    }

    // progress meter
    Rectangle {
        id: track
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.62
        width: parent.width * 0.24
        height: Math.max(2, parent.height * 0.0018)
        radius: height / 2
        color: "%(border)s"

        Rectangle {
            id: fill
            height: parent.height
            radius: parent.radius
            width: parent.width * Math.min(root.stage / 6.0, 1.0)
            color: "%(cyan)s"
            Behavior on width {
                NumberAnimation { duration: 320; easing.type: Easing.OutCubic }
            }
        }

        // the glow is a blurless stack of translucent bars: cheap, and the
        // splash must not depend on graphics effects being available
        Repeater {
            model: 3
            Rectangle {
                height: track.height + (index + 1) * (root.height * 0.004)
                width: fill.width
                y: (track.height - height) / 2
                radius: height / 2
                color: "%(cyan)s"
                opacity: 0.16 / (index + 1)
            }
        }
    }
}
""" % {"abyss": ABYSS, "cyan": CYAN, "dim": TEXT_DIM, "border": BORDER}
w(LNF + "/contents/splash/Splash.qml", SPLASH)

print("generated ->", OUT)
