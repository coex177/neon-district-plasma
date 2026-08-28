"""NEON DISTRICT -- single source of truth for every theme variant.

Design rules:
  * Surfaces are near-black with a cool cast, never pure grey.
  * Text is a desaturated cool white; full saturation is reserved for accents
    so the neon reads as light, not as noise.
  * The primary accent carries focus, selection and links. The secondary
    carries hover and active marks. Everything else is semantic only.

A variant supplies a handful of colours; every other role is derived by
*relative luminance*, not by HSL lightness. That distinction is the whole
point: cyan at HSL lightness 0.60 is more than twice as luminous as orange at
the same value, so deriving on lightness silently destroys contrast when the
hue changes. Deriving on luminance keeps every text/background pair as legible
in one variant as in another, and CONTRACTS below asserts it at build time.

Select a variant with the ND_VARIANT environment variable or the `active`
file in this directory. Default is "cyan".
"""
import colorsys
import os

# ---------------------------------------------------------------- colour ---
def rgb(h):
    """'#RRGGBB' -> 'R,G,B' (the format KDE .colors files want)."""
    h = h.lstrip("#")
    return "%d,%d,%d" % (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgbt(h):
    """'#RRGGBB' -> (r, g, b) ints."""
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgbf(h):
    """'#RRGGBB' -> (r, g, b) floats in 0..1, for cairo."""
    return tuple(c / 255.0 for c in rgbt(h))


def mix(a, b, t):
    """Blend two hex colors, t=0 -> a, t=1 -> b."""
    ca, cb = rgbt(a), rgbt(b)
    return "#%02x%02x%02x" % tuple(
        int(round(ca[i] + (cb[i] - ca[i]) * t)) for i in range(3)
    )


def _hex(r, g, b):
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hexcol):
    """WCAG relative luminance."""
    r, g, b = rgbf(hexcol)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def at_luminance(hue, sat, target):
    """The colour of the given hue/saturation whose luminance matches target.

    Binary search on HSL lightness. Not every (hue, sat) can reach every
    luminance at full saturation -- a vivid orange simply is not as bright as
    a vivid cyan -- so callers that need a specific *appearance* should pass a
    literal instead of asking for an unreachable luminance.
    """
    lo, hi = 0.0, 1.0
    for _ in range(32):
        mid = (lo + hi) / 2.0
        if luminance(_hex(*colorsys.hls_to_rgb(hue / 360.0, mid, sat))) < target:
            lo = mid
        else:
            hi = mid
    return _hex(*colorsys.hls_to_rgb(hue / 360.0, (lo + hi) / 2.0, sat))


def hue_of(hexcol):
    return colorsys.rgb_to_hls(*rgbf(hexcol))[0] * 360.0


def sat_of(hexcol):
    return colorsys.rgb_to_hls(*rgbf(hexcol))[2]


# ---------------------------------------------------------------- ladders ---
# (role, hue, saturation, target luminance) -- measured from the original
# hand-tuned cyan palette, then reused verbatim by every variant so the
# surface and text contrast never drifts between themes.
SURFACE_LADDER = [
    ("ABYSS",     0.47, 0.0016),   # deepest: text views, terminal
    ("BASE",      0.38, 0.0031),   # window background
    ("HEADER",    0.35, 0.0041),   # headers, titlebars
    ("SURFACE",   0.32, 0.0053),   # buttons, raised chrome
    ("SURFACE_2", 0.31, 0.0082),   # hover, alternate rows, tooltips
    ("BORDER",    0.29, 0.0163),
    ("BORDER_HI", 0.31, 0.0344),
]
TEXT_LADDER = [
    ("TEXT",       0.49, 0.7399),
    ("TEXT_DIM",   0.20, 0.2478),
    ("TEXT_FAINT", 0.21, 0.0840),
]
# Selection is a dark plate with a neon edge and neon text, so the accent
# reads as emitted light rather than as a painted block.
SELECTION_LADDER = [
    ("SEL_BG",     0.61, 0.0176),
    ("SEL_HOVER",  0.60, 0.0438),
    ("SEL_FG_DIM", 0.45, 0.4225),
]

# Pairs that must stay legible in every variant, asserted at import.
CONTRACTS = [
    ("TEXT",       "BASE",      7.0),
    ("TEXT",       "ABYSS",     7.0),
    ("TEXT_DIM",   "BASE",      4.5),
    ("SEL_FG",     "SEL_BG",    4.5),
    ("SEL_FG",     "SEL_HOVER", 4.0),
    ("PRIMARY",    "BASE",      4.5),
    ("TEXT",       "SEL_BG",    4.5),
    ("PRIMARY_TEXT", "PRIMARY_DEEP", 4.5),
]

# ---------------------------------------------------------------- variants ---
VARIANTS = {
    "cyan": dict(
        name="Neon District",
        id="NeonDistrict",
        rdn="com.coex.neondistrict",
        primary="#00E5FF",          # electric cyan
        secondary="#FF2D95",        # hot magenta
        surface_hue=226,
        text_hue=216,
        sel_hue=196,
        positive="#00FF9C",
        caution="#FFB300",
        negative="#FF3B5C",
        visited="#A855F7",
        wallpaper_seed=20260822,
        sky_stops=[(0.00, "#020308"), (0.40, "#04060F"),
                   (0.75, "#0A0E20"), (1.00, "#1B2242")],
        ground="#05070F",
        haze="#232F52",
        fog_base="#0C1730",
        pools=[(0.24, 0.74, 0.60, "secondary", 0.30),
               (0.76, 0.70, 0.52, "primary",   0.27),
               (0.50, 0.30, 0.62, "visited",   0.07),
               (0.04, 0.56, 0.36, "primary",   0.09),
               (0.94, 0.62, 0.30, "secondary", 0.08)],
        horizon=[(0.00, "secondary", 0.35), (0.28, "secondary", 0.85),
                 (0.58, "primary",   0.95), (0.86, "primary",   0.45),
                 (1.00, "visited",   0.28)],
        # skyline layers, far -> near; far ones sit closer to the haze colour
        layers=["#1E2848", "#151D38", "#0C1226", "#060916", "#020409"],
        # The cyan palette was hand-tuned and signed off before the ladders
        # existed. Derivation reproduces it to within a unit or two, but these
        # pin the approved values exactly so re-installing never shifts a look
        # already in use.
        overrides=dict(
            SURFACE="#0D1019", TEXT="#D3E1F0", TEXT_DIM="#7A89A6",
            TEXT_FAINT="#46526B", SEL_BG="#0C2732", SEL_HOVER="#14404F",
            SEL_FG_DIM="#6FB9C8", PRIMARY_DIM="#00A9C4",
        ),
        # Hand-picked deeper-end blues so a folder never becomes a slab of
        # full-intensity neon. Other variants derive these (see ICON_BLUES).
        icon_overrides={
            "#3daee9": "#10BFD8", "#1d99f3": "#0CAFCC", "#22a7f0": "#14C2DC",
            "#20bcfa": "#2ED6EC", "#3498db": "#0FA8C4", "#197cf1": "#0A93B8",
            "#2980b9": "#0B7B90", "#4183d7": "#0A7E96", "#93cee9": "#8FE9F5",
            "#3593e6": "#0FA8C4", "#147cdc": "#0A93B8",
            "#27ae60": "#17C97C", "#2ecc71": "#00FF9C", "#1cdc9a": "#5FFFC0",
            "#da4453": "#FF3B5C", "#ed1515": "#FF2038", "#c0392b": "#D62F45",
            "#e74c3c": "#FF4A5F", "#fdbc4b": "#FFC94D", "#f67400": "#FF8C00",
            "#fd8c08": "#FFB300", "#c9ce3b": "#C9E63B", "#9b59b6": "#A855F7",
            "#8e44ad": "#8B3FD9", "#aa478a": "#D14A96",
        },
    ),
    "ember": dict(
        name="Neon District Ember",
        id="NeonDistrictEmber",
        rdn="com.coex.neondistrict.ember",
        primary="#FF9526",          # sodium-vapour orange, a true 31 deg
                            # rather than the 25 deg that read as red
        secondary="#00D9C0",        # teal, the classic complement to orange
        surface_hue=228,            # surfaces stay cool so the orange reads hot
        text_hue=216,
        sel_hue=32,
        sel_sat_scale=0.65,
        positive="#00FF9C",
        # Caution cannot stay amber here -- it would be indistinguishable from
        # the primary -- so it moves to a clearly separated yellow.
        caution="#FFE01A",
        negative="#FF3355",
        visited="#C77DFF",
        wallpaper_seed=20260828,
        # Cool indigo overhead falling to a hot sodium glow at street level --
        # the way real light pollution actually stacks.
        # the warm glow is kept low and tight, so the upper sky stays near
        # black and the orange reads as light pollution rather than sepia wash
        sky_stops=[(0.00, "#010104"), (0.62, "#040308"),
                   (0.88, "#1B1006"), (1.00, "#5A340A")],
        ground="#080503",
        haze="#3E2A14",
        fog_base="#2E1A06",
        pools=[(0.32, 0.78, 0.46, "primary",   0.42),
               (0.76, 0.74, 0.34, "secondary", 0.18),
               (0.50, 0.26, 0.55, "visited",   0.04),
               (0.05, 0.70, 0.28, "primary",   0.15),
               (0.93, 0.72, 0.24, "secondary", 0.09)],
        horizon=[(0.00, "visited",   0.25), (0.24, "primary",   0.80),
                 (0.55, "primary",   0.95), (0.82, "secondary", 0.40),
                 (1.00, "secondary", 0.22)],
        layers=["#372A24", "#241A15", "#150E0B", "#0A0605", "#020101"],
    ),
    "violet": dict(
        name="Neon District Ultraviolet",
        id="NeonDistrictUltraviolet",
        rdn="com.coex.neondistrict.ultraviolet",
        primary="#B565FF",          # electric violet
        secondary="#00E5FF",        # cyan, ~85 deg away: clean separation
        surface_hue=240,            # surfaces lean violet rather than blue
        text_hue=232,
        sel_hue=274,
        # violet carries only ~40% of cyan's luminance, so the plate goes deeper
        sel_lum_scale=0.60,
        positive="#00FF9C",
        caution="#FFB300",
        negative="#FF3B5C",
        # violet is the primary here, so visited links move to pink
        visited="#FF7AD9",
        wallpaper_seed=20260901,
        # Violet has to desaturate toward white to reach Breeze's source
        # luminance, which left folders pastel lavender. Scaling the primary
        # family down keeps them a rich violet; the other families are
        # unaffected.
        icon_lum_scales={"primary": 0.52},
        sky_stops=[(0.00, "#030209"), (0.55, "#06040F"),
                   (0.86, "#130921"), (1.00, "#341450")],
        ground="#06040C",
        haze="#302250",
        fog_base="#1A0E30",
        pools=[(0.30, 0.80, 0.46, "primary",   0.38),
               (0.78, 0.74, 0.36, "secondary", 0.20),
               (0.52, 0.24, 0.55, "primary",   0.03),
               (0.04, 0.70, 0.26, "visited",   0.11),
               (0.94, 0.72, 0.24, "primary",   0.10)],
        horizon=[(0.00, "visited",   0.30), (0.26, "primary",   0.85),
                 (0.56, "primary",   0.95), (0.84, "secondary", 0.55),
                 (1.00, "secondary", 0.28)],
        layers=["#2A2547", "#1E1935", "#130F22", "#0A0714", "#020106"],
    ),
}

_ACTIVE = os.environ.get("ND_VARIANT")
if not _ACTIVE:
    _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "active")
    _ACTIVE = open(_f).read().strip() if os.path.exists(_f) else "cyan"
if _ACTIVE not in VARIANTS:
    raise SystemExit("unknown variant %r; have: %s"
                     % (_ACTIVE, ", ".join(sorted(VARIANTS))))

V = VARIANTS[_ACTIVE]
VARIANT = _ACTIVE

# --- derive ---------------------------------------------------------------
_g = globals()
for _role, _sat, _lum in SURFACE_LADDER:
    _g[_role] = at_luminance(V["surface_hue"], _sat, _lum)
for _role, _sat, _lum in TEXT_LADDER:
    _g[_role] = at_luminance(V["text_hue"], _sat, _lum)
# A warm plate at full selection saturation reads as brown mud; warm variants
# dial it back so the plate stays a neutral dark and the neon edge carries the
# colour.
_ss = V.get("sel_sat_scale", 1.0)
# Dark hues need a deeper plate to keep neon text legible on it: a vivid violet
# is only about a third as luminous as a vivid cyan, so the plate that works
# under cyan leaves violet at 3.9:1. sel_lum_scale deepens it per variant.
_sl = V.get("sel_lum_scale", 1.0)
for _role, _sat, _lum in SELECTION_LADDER:
    _g[_role] = at_luminance(V["sel_hue"], min(1.0, _sat * _ss), _lum * _sl)

PRIMARY      = V["primary"]
_ph, _ps     = hue_of(PRIMARY), sat_of(PRIMARY)
# Backgrounds that carry text sit at a fixed luminance so their contrast is
# identical across variants; the primary itself stays the vivid literal.
PRIMARY_DEEP = at_luminance(_ph, _ps, 0.1682)
PRIMARY_DIM  = at_luminance(_ph, _ps, 0.3236)
PRIMARY_TEXT = at_luminance(_ph, _ps, 0.9463)

SECONDARY     = V["secondary"]
SECONDARY_DIM = at_luminance(hue_of(SECONDARY), sat_of(SECONDARY), 0.12)

SEL_EDGE = PRIMARY
SEL_FG   = PRIMARY

for _role, _val in V.get("overrides", {}).items():
    _g[_role] = _val

POSITIVE = V["positive"]
CAUTION  = V["caution"]
NEGATIVE = V["negative"]
VISITED  = V["visited"]

# --- wallpaper scene ------------------------------------------------------
ROLE_COLOURS = {"primary": PRIMARY, "secondary": SECONDARY, "visited": VISITED,
                "positive": POSITIVE, "caution": CAUTION, "negative": NEGATIVE}
SKY_STOPS = V["sky_stops"]
GROUND    = V["ground"]
HAZE      = V["haze"]
FOG_BASE  = V["fog_base"]
POOLS     = [(x, y, r, ROLE_COLOURS[role], a) for x, y, r, role, a in V["pools"]]
LAYER_COLOURS = V["layers"]

# Breeze's accent blues, re-hued onto the primary. Preserving each source
# colour's luminance keeps the icon set's internal light/dark relationships --
# folder body vs folder tab vs highlight -- identical across variants.
# Every Breeze family is re-hued onto the corresponding palette role, not just
# the blues. Otherwise a variant whose caution colour differs from the original
# amber ends up with warning icons in its own primary hue -- ember's orange
# warning triangle was indistinguishable from its orange folders.
# (sources, target role, saturation multiplier, luminance scale, luminance cap)
#
# The luminance scale matters as much as the hue. Hues are not equally bright:
# holding a source colour's luminance while re-hueing amber to yellow produced
# an olive warning triangle, because yellow is naturally far more luminous and
# forcing it down to amber's level makes mud. Each family is scaled toward what
# its target hue can actually do vividly, then capped so nothing blows out.
# (name, sources, target role, saturation multiplier, luminance scale, cap)
_BREEZE_FAMILIES = [
    ("primary",
     ["#3daee9", "#1d99f3", "#22a7f0", "#20bcfa", "#3498db", "#197cf1",
      "#2980b9", "#4183d7", "#93cee9", "#3593e6", "#147cdc"],
     PRIMARY,  0.85, 1.00, 0.80),
    ("positive", ["#27ae60", "#2ecc71", "#1cdc9a"], POSITIVE, 0.85, 1.15, 0.78),
    ("negative", ["#da4453", "#ed1515", "#c0392b", "#e74c3c"],
     NEGATIVE, 0.90, 1.00, 0.60),
    ("caution",  ["#fdbc4b", "#f67400", "#fd8c08", "#c9ce3b"],
     CAUTION,  0.90, 1.70, 0.72),
    ("visited",  ["#9b59b6", "#8e44ad", "#aa478a"], VISITED, 0.85, 1.10, 0.65),
]
# Per-variant tuning: a hue that has to desaturate toward white to reach the
# source luminance (violet, notably) ends up pastel. Scaling that family down
# keeps the icon rich without touching the others.
_ICON_LUM = V.get("icon_lum_scales", {})
_ICON_SAT = V.get("icon_sat_scales", {})
ICON_RECOLOR = {}
for _fname, _srcs, _target, _satmul, _lscale, _lcap in _BREEZE_FAMILIES:
    _th, _ts = hue_of(_target), sat_of(_target)
    _lscale *= _ICON_LUM.get(_fname, 1.0)
    _satmul *= _ICON_SAT.get(_fname, 1.0)
    for _b in _srcs:
        _tl = min(_lcap, luminance(_b) * _lscale)
        ICON_RECOLOR[_b] = at_luminance(_th, min(1.0, _ts * _satmul), _tl)
ICON_RECOLOR.update(V.get("icon_overrides", {}))
HORIZON_STOPS = [(pos, ROLE_COLOURS[role], a) for pos, role, a in V["horizon"]]

NAME = V["name"]
ID   = V["id"]
RDN  = V["rdn"]
WALLPAPER_SEED = V.get("wallpaper_seed", 20260822)

# --- legacy aliases (generators predate the multi-variant rename) ----------
CYAN, CYAN_DIM, CYAN_DEEP, CYAN_TEXT = PRIMARY, PRIMARY_DIM, PRIMARY_DEEP, PRIMARY_TEXT
MAGENTA, MAGENTA_DIM = SECONDARY, SECONDARY_DIM
ACID, AMBER, RED, VIOLET = POSITIVE, CAUTION, NEGATIVE, VISITED

# --- enforce --------------------------------------------------------------
def check(strict=True):
    """Verify the legibility contracts. Returns a list of failures."""
    bad = []
    for fg, bg, need in CONTRACTS:
        got = contrast(_g[fg], _g[bg])
        if got < need:
            bad.append("%s on %s: %.2f:1 (need %.1f:1)" % (fg, bg, got, need))
    if bad and strict:
        raise SystemExit("variant %r fails legibility:\n  %s"
                         % (VARIANT, "\n  ".join(bad)))
    return bad


check()
