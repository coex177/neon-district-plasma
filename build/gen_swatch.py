#!/usr/bin/env python3
"""Render a UI sample for the active variant -- what the chrome will look like."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import palette as P

F  = "/usr/share/fonts/ndiscover-exo-2-fonts/Exo2-Regular.otf"
FM = "/usr/share/fonts/ndiscover-exo-2-fonts/Exo2-Medium.otf"
S = 2
font  = ImageFont.truetype(F, 15 * S)
fontm = ImageFont.truetype(FM, 13 * S)
fonts = ImageFont.truetype(F, 11 * S)

W, H = 760, 400
img = Image.new("RGB", (W * S, H * S), P.rgbt(P.ABYSS))
d = ImageDraw.Draw(img)
rt = P.rgbt

# window
d.rounded_rectangle([16*S, 16*S, (W-16)*S, (H-16)*S], radius=8*S,
                    fill=rt(P.BASE), outline=rt(P.BORDER), width=1*S)
# titlebar
d.rounded_rectangle([16*S, 16*S, (W-16)*S, 56*S], radius=8*S, fill=rt(P.HEADER))
d.rectangle([16*S, 46*S, (W-16)*S, 56*S], fill=rt(P.HEADER))
d.text((36*S, 36*S), P.NAME, font=fontm, fill=rt(P.TEXT), anchor="lm")
for i, c in enumerate((P.NEGATIVE, P.CAUTION, P.POSITIVE)):
    d.ellipse([(W-52-i*22)*S, 30*S, (W-40-i*22)*S, 42*S], fill=rt(c))

# menu with selection
mx, my = 36, 76
d.rounded_rectangle([mx*S, my*S, (mx+300)*S, (my+180)*S], radius=6*S,
                    fill=rt(P.SURFACE), outline=rt(P.BORDER), width=1*S)
rows = ["New Window", "Open File…", "Save All", "Preferences"]
for i, r in enumerate(rows):
    ry = my + 12 + i*40
    if i == 0:
        d.rounded_rectangle([(mx+6)*S, ry*S, (mx+294)*S, (ry+32)*S],
                            radius=4*S, fill=rt(P.SEL_BG))
        d.rectangle([(mx+6)*S, ry*S, (mx+9)*S, (ry+32)*S], fill=rt(P.SEL_EDGE))
        d.text(((mx+24)*S, (ry+16)*S), r, font=font, fill=rt(P.SEL_FG), anchor="lm")
        d.text(((mx+284)*S, (ry+16)*S), "›", font=font, fill=rt(P.SEL_FG), anchor="rm")
    else:
        d.text(((mx+24)*S, (ry+16)*S), r, font=font, fill=rt(P.TEXT), anchor="lm")
        d.text(((mx+284)*S, (ry+16)*S), "Ctrl+%d" % i, font=fonts,
               fill=rt(P.TEXT_DIM), anchor="rm")

# right column: accents and semantics
cx = 368
d.text((cx*S, 84*S), "ACCENTS", font=fonts, fill=rt(P.TEXT_DIM))
sw = [("primary", P.PRIMARY), ("secondary", P.SECONDARY), ("deep", P.PRIMARY_DEEP),
      ("positive", P.POSITIVE), ("caution", P.CAUTION), ("negative", P.NEGATIVE)]
for i, (lbl, col) in enumerate(sw):
    r, c = divmod(i, 3)
    x = cx + c*112; y = 104 + r*52
    d.rounded_rectangle([x*S, y*S, (x+96)*S, (y+30)*S], radius=4*S, fill=rt(col))
    d.text((x*S, (y+40)*S), lbl, font=fonts, fill=rt(P.TEXT_DIM))

# text ladder + a focused field
d.text((cx*S, 224*S), "Primary text on window background", font=font, fill=rt(P.TEXT))
d.text((cx*S, 248*S), "Secondary, dimmed", font=font, fill=rt(P.TEXT_DIM))
d.text((cx*S, 272*S), "A hyperlink", font=font, fill=rt(P.PRIMARY))
d.rounded_rectangle([cx*S, 296*S, (cx+330)*S, 334*S], radius=4*S,
                    fill=rt(P.ABYSS), outline=rt(P.PRIMARY), width=2*S)
d.text(((cx+14)*S, 315*S), "focused input", font=font, fill=rt(P.TEXT), anchor="lm")

img = img.resize((W, H), Image.LANCZOS)
out = sys.argv[1] if len(sys.argv) > 1 else "swatch.png"
img.save(out)
print(out)
