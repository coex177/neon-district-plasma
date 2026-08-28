#!/usr/bin/env python3
"""Build the Neon District Kvantum theme.

Rather than hand-editing a hundred shades, this re-maps KvArcDark's whole
palette through one rule set: neutrals are re-projected onto our dark ramp,
and each chromatic family is snapped to the palette hue that carries the same
meaning. Relative lightness is preserved, so every bevel, border and hover
state the original theme drew still reads correctly.
"""
import colorsys, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from palette import *   # noqa

SRC = "/usr/share/Kvantum/KvArcDark"
OUT = os.path.join(ROOT, "dist", VARIANT, "Kvantum", ID)
os.makedirs(OUT, exist_ok=True)

# neutral ramp: source lightness -> our surface/text ladder
RAMP = [
    (0.00, "#000000"), (0.07, "#03040A"), (0.13, ABYSS),   (0.19, BASE),
    (0.25, SURFACE),   (0.31, SURFACE_2), (0.40, BORDER),  (0.50, BORDER_HI),
    (0.62, TEXT_FAINT),(0.74, TEXT_DIM),  (0.87, TEXT),    (1.00, "#FFFFFF"),
]

# The cyan family is what Arc used as a *background* for text (menu
# highlights, selected rows, checked items). Matching Arc's luminance exactly
# only reproduces its mediocre 3.1:1 against white, so the whole family is
# scaled down to clear 4.5:1 while keeping its internal light/dark
# relationships intact -- gradients and bevels still read correctly.
CYAN_LUM_SCALE = 0.59

# hue window -> (target hue, target saturation) by meaning
FAMILIES = [
    ((185, 260), CYAN),      # Arc's blue accent -> our primary
    ((260, 330), MAGENTA),   # purples -> secondary
    ((330, 361), RED), ((0, 18), RED),
    ((18, 68), AMBER),
    ((68, 185), ACID),
]


def hl(hexcol):
    r, g, b = rgbf(hexcol)
    return colorsys.rgb_to_hls(r, g, b)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(r, g, b):
    """WCAG relative luminance from 0..1 sRGB components."""
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def at_luminance(hue, sat, target):
    """Lightness for (hue, sat) whose relative luminance matches target.

    HSL lightness is not perceptual: cyan at lightness 0.60 is more than twice
    as luminous as blue at the same value. Re-hueing on lightness alone
    therefore destroys the contrast the source theme was designed around --
    Arc's highlight against white text drops from 3.1:1 to 1.5:1. Matching
    luminance instead keeps every foreground/background pair as legible as it
    was before the re-colour.
    """
    lo, hi = 0.0, 1.0
    for _ in range(32):
        mid = (lo + hi) / 2.0
        if luminance(*colorsys.hls_to_rgb(hue, mid, sat)) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def neutral(l):
    for i in range(len(RAMP) - 1):
        l0, c0 = RAMP[i]
        l1, c1 = RAMP[i + 1]
        if l0 <= l <= l1:
            t = 0 if l1 == l0 else (l - l0) / (l1 - l0)
            return mix(c0, c1, t)
    return RAMP[-1][1]


def remap(hexcol):
    h, l, s = hl(hexcol)
    if s < 0.16:
        return neutral(l)
    hue = h * 360.0
    target = CYAN
    for (lo, hi), col in FAMILIES:
        if lo <= hue < hi:
            target = col
            break
    th, tl, ts = hl(target)
    scale = CYAN_LUM_SCALE if target == CYAN else 1.0
    # take the target's hue, push saturation up so accents read as neon rather
    # than pastel, then place the result at the source's own luminance so its
    # contrast against whatever sits on top of it is preserved
    ns = min(1.0, s * 0.35 + ts * 0.65 + 0.15)
    nl = at_luminance(th, ns, luminance(*rgbf(hexcol)) * scale)
    r, g, b = colorsys.hls_to_rgb(th, nl, ns)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


HEX = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b")


def convert(text):
    def sub(m):
        raw = m.group(1)
        base, alpha = raw[:6], raw[6:]
        return remap("#" + base) + alpha
    return HEX.sub(sub, text)


# ---- SVG -----------------------------------------------------------------
# Selection elements get a second, targeted pass. The generic remap keeps the
# accent family cyan, which is right for progress fills and slider handles --
# but a selected row is a *background for text*, so it becomes a dark plate
# with a neon left edge instead. Each 9-patch piece is its own <path>, so the
# interior and the left edge can be tinted independently.
SEL_PREFIXES = ("menuitem-toggled", "menuitem-pressed", "menuitem-focused",
                "itemview-toggled", "itemview-pressed", "itemview-focused",
                "menubaritem-toggled", "menubaritem-pressed")
EDGE_SUFFIXES = ("-left", "-topleft", "-bottomleft")
# Submenu arrows on the selected row are <use> refs to one shared arrow group
# whose fill lives on the group itself. Recolouring that group in place would
# turn every arrow in the theme neon, so a selected-state clone is added and
# only the menu's focused arrows are repointed at it.
ARROW_SRC = "flat-arrow-down-normal"
ARROW_CLONE = "nd-arrow-selected"
SEL_INDICATORS = ("menuitem-left-focused", "menuitem-right-focused")

# Shapes are a mix of <path> and <rect>, attribute order varies, and some
# inherit their fill from a parent group rather than carrying one. So match the
# whole tag by id and set the fill wherever it actually lives -- editing the
# style when one is present, otherwise writing the attribute in.
SHAPE = re.compile(r"<(path|rect|circle|ellipse|polygon)\b[^>]*/?>")
ID_ATTR = re.compile(r'\bid="([^"]+)"')
STYLE_FILL = re.compile(r'(style="[^"]*?fill:)(#[0-9a-fA-F]{6}|url\([^)]*\)|none)')
FILL_ATTR = re.compile(r'(\bfill=")([^"]*)(")')


def retint_selection(text):
    def sub(m):
        tag = m.group(0)
        eid = ID_ATTR.search(tag)
        if not eid:
            return tag
        name = eid.group(1)
        if name.startswith(SEL_PREFIXES):
            fill = SEL_EDGE if name.endswith(EDGE_SUFFIXES) else SEL_BG
        else:
            return tag
        if STYLE_FILL.search(tag):
            return STYLE_FILL.sub(lambda s: s.group(1) + fill, tag, count=1)
        if FILL_ATTR.search(tag):
            return FILL_ATTR.sub(lambda s: s.group(1) + fill + s.group(3), tag, count=1)
        # no fill of its own: it inherits one, so write an explicit override
        close = "/>" if tag.endswith("/>") else ">"
        return tag[: -len(close)] + ' fill="%s"' % fill + close
    return SHAPE.sub(sub, text)


def _matching_close(text, open_start):
    """End index of the </g> matching the <g> that starts at open_start."""
    depth, i = 0, open_start
    while i < len(text):
        if text.startswith("<g", i):
            depth += 1
            i = text.index(">", i) + 1
            continue
        if text.startswith("</g>", i):
            depth -= 1
            i += 4
            if depth == 0:
                return i
            continue
        i += 1
    raise ValueError("unbalanced <g> for " + ARROW_SRC)


def add_selected_arrow(text):
    """Clone the shared arrow group in the selected text colour."""
    m = re.search(r'<g[^>]*id="%s"[^>]*>' % re.escape(ARROW_SRC), text)
    if not m:
        return text
    end = _matching_close(text, m.start())
    block = text[m.start():end]
    clone = block.replace('id="%s"' % ARROW_SRC, 'id="%s"' % ARROW_CLONE, 1)
    clone = re.sub(r"fill:#(?:fff|ffffff)\b", "fill:%s" % SEL_FG, clone, count=1)
    text = text[:end] + clone + text[end:]

    def repoint(mm):
        tag = mm.group(0)
        eid = ID_ATTR.search(tag)
        if eid and eid.group(1) in SEL_INDICATORS:
            return tag.replace("#" + ARROW_SRC, "#" + ARROW_CLONE)
        return tag
    return re.sub(r"<use\b[^>]*/?>", repoint, text)


svg = open(os.path.join(SRC, "KvArcDark.svg")).read()
svg = add_selected_arrow(retint_selection(convert(svg)))
open(os.path.join(OUT, "%s.svg" % ID), "w").write(svg)

# ---- config --------------------------------------------------------------
cfg = convert(open(os.path.join(SRC, "KvArcDark.kvconfig")).read())

OVERRIDES = {
    # frosted popups: Kvantum can thin and blur menus without touching the SVG
    "composite": "true",
    "translucent_windows": "false",
    "blurring": "true",
    "popup_blurring": "true",
    "reduce_menu_opacity": "12",
    "menu_shadow_depth": "7",
    "tooltip_shadow_depth": "7",
    "animate_states": "true",
    "scroll_width": "10",
    "slider_width": "6",
    "slider_handle_width": "18",
    "tree_branch_line": "true",
    "author": "Neon District",
    "comment": "Neon-noir Kvantum theme: near-black surfaces, cyan primary, magenta secondary.",
}
for key, val in OVERRIDES.items():
    pat = re.compile(r"^%s=.*$" % re.escape(key), re.M)
    if pat.search(cfg):
        cfg = pat.sub("%s=%s" % (key, val), cfg, count=1)
    else:
        cfg = cfg.replace("[%General]", "[%%General]\n%s=%s" % (key, val), 1)

COLORS = {
    "window.color": BASE,
    "base.color": ABYSS,
    "alt.base.color": "#0A0D16",
    "button.color": SURFACE,
    "light.color": BORDER_HI,
    "mid.light.color": BORDER,
    "dark.color": "#020306",
    "mid.color": SURFACE_2,
    "highlight.color": SEL_BG,
    "inactive.highlight.color": mix(SEL_BG, BASE, 0.5),
    "text.color": TEXT,
    "window.text.color": TEXT,
    "button.text.color": TEXT,
    "disabled.text.color": TEXT_FAINT,
    "tooltip.text.color": TEXT,
    "highlight.text.color": SEL_FG,
    "link.color": CYAN,
    "link.visited.color": VIOLET,
}
# Per-state text colours live inside their own sections, and the source uses
# the named colour "white" there, which the hex remap cannot see. The selected
# row now carries neon text, so these have to be set explicitly.
SECTION_COLORS = {
    "MenuItem":    {"text.focus.color": SEL_FG, "text.press.color": SEL_FG,
                    "text.toggle.color": SEL_FG, "text.normal.color": TEXT},
    "ItemView":    {"text.focus.color": SEL_FG, "text.press.color": SEL_FG,
                    "text.toggle.color": SEL_FG, "text.normal.color": TEXT},
    "MenuBarItem": {"text.focus.color": SEL_FG, "text.press.color": SEL_FG,
                    "text.toggle.color": SEL_FG, "text.normal.color": TEXT},
}
for section, entries in SECTION_COLORS.items():
    m = re.search(r"^\[%s\]$" % re.escape(section), cfg, re.M)
    if not m:
        continue
    end = cfg.find("\n[", m.end())
    end = len(cfg) if end == -1 else end
    body = cfg[m.end():end]
    for key, val in entries.items():
        pat = re.compile(r"^%s=.*$" % re.escape(key), re.M)
        if pat.search(body):
            body = pat.sub("%s=%s" % (key, val), body, count=1)
        else:
            body = "\n%s=%s" % (key, val) + body
    cfg = cfg[:m.end()] + body + cfg[end:]

for key, val in COLORS.items():
    pat = re.compile(r"^%s=.*$" % re.escape(key), re.M)
    if pat.search(cfg):
        cfg = pat.sub("%s=%s" % (key, val), cfg, count=1)
    else:
        cfg = cfg.replace("[GeneralColors]", "[GeneralColors]\n%s=%s" % (key, val), 1)

open(os.path.join(OUT, "%s.kvconfig" % ID), "w").write(cfg)
print("kvantum theme ->", OUT)
for probe in ["#5294e2", "#383c4a", "#404552", "#22252e", "#b74aff", "#d7d7d7"]:
    out = remap(probe)
    src_l = luminance(*rgbf(probe))
    out_l = luminance(*rgbf(out))
    print("   %s -> %s   luminance %.3f -> %.3f" % (probe, out, src_l, out_l))
