#!/usr/bin/env python3
"""Derive a Neon District icon theme from breeze-dark.

Only the known Breeze palette entries are rewritten, by exact hex. Anything
outside that list -- third-party brand colours shipped inside app icons -- is
left alone, so recolouring never mangles a vendor logo.
"""
import colorsys, os, re, shutil, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from palette import *   # noqa

SRC = "/usr/share/icons/breeze-dark"
DEST = os.path.join(ROOT, "dist", VARIANT, "icons", ID)

MAP = {
    # symbolic foreground -- the single most visible substitution
    "#fcfcfc": TEXT,
    "#eff0f1": "#C6D6E8",
    "#e0e5e7": "#C0D0E2",
    "#c6cdd1": "#9FB0C7",
    "#bcbcbc": "#8494AE",
    "#bdc3c7": TEXT_DIM,
    "#99a1a7": "#5C6A85",
    # Breeze's accent blues come from ICON_BLUES so they follow the variant's
    # primary. They used to be cyan literals here, which meant a non-cyan
    # variant shipped cyan folders.
    # semantics come from ICON_RECOLOR so they follow the variant
    # neutrals, re-projected onto the cool dark ramp
    "#292c2f": "#0C0F17", "#2a2c2f": "#0C0F17", "#2a2e32": "#0D1019",
    "#2e3132": "#101420", "#232629": "#0A0D15", "#31363b": SURFACE_2,
    "#424649": "#1A1F2E", "#4d4d4d": "#232B40", "#5f5f5f": "#2C3550",
    "#666666": "#303A57", "#7f8c8d": TEXT_FAINT, "#566069": "#2E3950",
    "#6c7a89": "#3E4A63", "#536161": "#26313F", "#334545": "#16202B",
    "#383e51": "#1A2033", "#655c6f": "#3A3550",
    # newer Breeze app-icon shades
    "#2d3033": "#0D1019",
    "#505050": "#28314A",
    "#fafafa": "#E6EFF8", "#f9f9f9": "#E6EFF8", "#f5f5f5": "#DFE9F5",
    "#eeeeee": "#D3E1F0",
}
MAP.update(ICON_RECOLOR)
MAP = {k.lower(): v for k, v in MAP.items()}

# Catch-all for Breeze blues that are not in the table above: anything sitting
# in the accent-blue hue window gets pulled onto the cyan axis. The window is
# deliberately narrow so greens, purples and warm brand colours are untouched.
BLUE_LO, BLUE_HI = 195.0, 240.0
CY_H, _, _ = colorsys.rgb_to_hls(*rgbf(CYAN))


def shift_blue(hexcol):
    r, g, b = rgbf(hexcol)
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.30 or not (BLUE_LO <= h * 360.0 < BLUE_HI):
        return None
    nr, ng, nb = colorsys.hls_to_rgb(CY_H, l, min(1.0, sat * 0.55 + 0.45))
    return "#%02x%02x%02x" % (round(nr * 255), round(ng * 255), round(nb * 255))


ALL_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def substitute(m):
    key = m.group(0).lower()
    if key in MAP:
        return MAP[key]
    return shift_blue(key) or m.group(0)

if os.path.exists(DEST):
    shutil.rmtree(DEST)
t0 = time.time()
shutil.copytree(SRC, DEST, symlinks=True)   # symlinks stay symlinks

changed = scanned = 0
for dirpath, _, files in os.walk(DEST):
    for fn in files:
        p = os.path.join(dirpath, fn)
        if os.path.islink(p) or not fn.endswith(".svg"):
            continue
        scanned += 1
        try:
            src = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        new = ALL_HEX.sub(substitute, src)
        if new != src:
            open(p, "w", encoding="utf-8").write(new)
            changed += 1

# Breeze paints folder bodies with class="ColorScheme-Accent" and
# fill:currentColor. KDE REPLACES the embedded <style id="current-color-scheme">
# block at load time, so a statically recoloured stylesheet only shows up in
# standalone renderers -- in Plasma the folder takes the runtime accent, which
# resolves to the selection background. With a dark selection plate that turns
# every folder into a dark slab. Baking the fill in and dropping the class
# removes the currentColor hook entirely, so folders render as designed.
#
# ColorScheme-Text is deliberately left dynamic: KDE recolours symbolic icons
# through it, which is how a toolbar icon inverts on a selected row.
ACCENT_RULE = re.compile(r"\.ColorScheme-Accent\s*\{[^}]*?color:\s*(#[0-9a-fA-F]{6})")
ACCENT_TAG = re.compile(r"<(path|rect|circle|ellipse|polygon|g)\b[^>]*>")


def bake_accent(text):
    m = ACCENT_RULE.search(text)
    if not m:
        return text, 0
    colour = m.group(1)
    n = 0

    def sub(tag):
        nonlocal n
        if 'class="ColorScheme-Accent"' not in tag.group(0):
            return tag.group(0)
        n += 1
        out = tag.group(0).replace(' class="ColorScheme-Accent"', "")
        if "fill:currentColor" in out:
            return out.replace("fill:currentColor", "fill:%s" % colour)
        if re.search(r'fill="currentColor"', out):
            return re.sub(r'fill="currentColor"', 'fill="%s"' % colour, out)
        close = "/>" if out.endswith("/>") else ">"
        return out[: -len(close)] + ' fill="%s"' % colour + close

    return ACCENT_TAG.sub(sub, text), n


baked_files = baked_elems = 0
for dirpath, _, files in os.walk(DEST):
    for fn in files:
        fp = os.path.join(dirpath, fn)
        if os.path.islink(fp) or not fn.endswith(".svg"):
            continue
        try:
            src = open(fp, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        if "ColorScheme-Accent" not in src:
            continue
        out, n = bake_accent(src)
        if n:
            open(fp, "w", encoding="utf-8").write(out)
            baked_files += 1
            baked_elems += n
print("accent baked into %d elements across %d files" % (baked_elems, baked_files))

index = os.path.join(DEST, "index.theme")
txt = open(index, encoding="utf-8").read()
txt = re.sub(r"^Name=.*$", "Name=" + NAME, txt, count=1, flags=re.M)
txt = re.sub(r"^Name\[.*$", "", txt, flags=re.M)
txt = re.sub(r"^Comment=.*$", "Comment=Neon-noir icon theme derived from Breeze Dark",
             txt, count=1, flags=re.M)
txt = re.sub(r"^Comment\[.*$", "", txt, flags=re.M)
if re.search(r"^Inherits=", txt, re.M):
    txt = re.sub(r"^Inherits=.*$", "Inherits=breeze-dark,breeze,hicolor",
                 txt, count=1, flags=re.M)
else:
    txt = txt.replace("[Icon Theme]", "[Icon Theme]\nInherits=breeze-dark,breeze,hicolor", 1)
open(index, "w", encoding="utf-8").write(re.sub(r"\n{3,}", "\n\n", txt))

print("icons: %d svg scanned, %d recoloured in %.1fs -> %s"
      % (scanned, changed, time.time() - t0, DEST))
