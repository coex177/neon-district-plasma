# Neon District

A cyberpunk theme for KDE Plasma 6, generated from a single palette definition.

Change one hex in `palette.py`, run `./build.sh`, and the colour scheme, Plasma
style, Kvantum (Qt) theme, icon set, procedural 4K wallpaper, Konsole profile,
splash screen and GTK overlay all move together. Three variants ship; adding a
fourth is about ten lines.

| Variant | Primary | Secondary | Look |
|---------|---------|-----------|------|
| `cyan`  | `#00E5FF` electric cyan | `#FF2D95` hot magenta | cool neon-noir |
| `ember` | `#FF9526` sodium orange | `#00D9C0` teal | warm sodium-lit night |
| `violet`| `#B565FF` electric violet | `#00E5FF` cyan | deep ultraviolet night |

### Ultraviolet
![Ultraviolet wallpaper](previews/violet-wallpaper.png)
![Ultraviolet UI](previews/violet-ui.png)

### Ember
![Ember wallpaper](previews/ember-wallpaper.png)
![Ember UI](previews/ember-ui.png)

### Cyan
![Cyan wallpaper](previews/cyan-wallpaper.png)
![Cyan UI](previews/cyan-ui.png)

## Install

Built and tested on Fedora 44 / KDE Plasma 6.7 / Wayland. Other distributions
should work; the package names below will differ.

```sh
sudo dnf install kvantum kvantum-qt6 python3-numpy python3-pycairo \
                 librsvg2-tools ImageMagick \
                 jetbrains-mono-fonts ndiscover-exo-2-fonts

git clone https://github.com/coex177/neon-district-plasma.git
cd neon-district-plasma

./build.sh --all        # generate every variant (~90 MB each, mostly icons)
./install.sh violet     # install and apply one
```

`./switch.sh` lists the variants and shows which is active; `./switch.sh cyan`
builds on demand and switches. Scripts resolve their own location, so the
clone can live anywhere.

Optionally, `sudo ./install-system.sh <variant>` mirrors the colour scheme,
Plasma style, wallpaper and global theme into `/usr/share` and points the
plasmalogin greeter at them, so the login screen matches.

Log out and back in for the splash screen and login greeter; everything else
applies immediately.

## Uninstall

```sh
./uninstall.sh                 # restores the Plasma config captured at install
sudo ./uninstall-system.sh     # login screen + /usr/share
```

Variants coexist: each ships its own colour scheme, Plasma style, Kvantum
theme, icon set, wallpaper and splash under a distinct id, so switching only
changes the applied settings.

Each variant also has to dodge its own collisions: ember moves `caution` off
amber (it would be its own primary) and violet moves `visited` off violet (same
reason). A role that duplicates the primary is invisible as a signal.

## Requirements

`python3` with `numpy`, `pycairo` and `Pillow` for the generators; `rsvg-convert`
and ImageMagick for previews; Kvantum for Qt widget theming. The icon set is
derived from the installed `breeze-dark` theme at build time, so
`breeze-icon-theme` must be present.

## Adding a variant

A variant supplies a handful of colours in `VARIANTS` (palette.py); every other
role is derived. The derivation works on **relative luminance, not HSL
lightness** — cyan at lightness 0.60 is more than twice as luminous as orange
at the same value, so deriving on lightness silently destroys contrast the
moment the hue changes. The surface, text and selection ladders are measured
from the original hand-tuned cyan palette and reused verbatim, which is what
keeps every variant equally legible.

`CONTRACTS` asserts the pairs that must stay readable, and `check()` runs at
import — a variant that fails simply will not build. Roles that cannot be
derived because a hue physically cannot reach a luminance (a vivid orange is
not as bright as a vivid cyan) stay literals.

Wallpaper scene colours (`sky_stops`, `ground`, `haze`, `fog_base`, `pools`,
`horizon`, `layers`) are variant data too, so a new theme is not just the old
render with the accents swapped. The `cyan` variant carries `overrides` pinning
its hand-tuned values byte-for-byte, so re-installing never shifts a look
already in use.

## Palette

Surfaces are near-black with a cool violet-blue cast, never neutral grey. Text
is a desaturated cool white. Full saturation is reserved for accents, so the
neon reads as *light* rather than as noise.

| Role                  | Hex       |
|-----------------------|-----------|
| Abyss (views, term)   | `#04050B` |
| Base (windows)        | `#080A12` |
| Surface (buttons)     | `#0D1019` |
| Surface 2 (hover)     | `#121622` |
| Border                | `#1C2233` |
| Text                  | `#D3E1F0` |
| Text dim              | `#7A89A6` |
| **Cyan** (primary)    | `#00E5FF` |
| Cyan deep (fills)     | `#007E8C` |
| Selection plate       | `#0C2732` |
| Selection edge / text | `#00E5FF` |
| **Magenta** (2nd)     | `#FF2D95` |
| Violet (visited)      | `#A855F7` |
| Acid (positive)       | `#00FF9C` |
| Amber (neutral)       | `#FFB300` |
| Red (negative)        | `#FF3B5C` |

Cyan is focus, selection and links. Magenta is hover and secondary marks.
Everything else is semantic only.

**Selection** is a dark plate with a neon left edge and neon text, not a
coloured pill. A selected row in a long menu or a file list would otherwise
become a slab of saturated colour; this way the accent reads as emitted light.
`gen_kvantum.py` applies it as a targeted second pass over the selection
elements only, so progress fills, slider handles and check marks keep their
solid cyan (`#007E8C`).

## What gets installed

| Component        | Where                                              |
|------------------|----------------------------------------------------|
| Colour scheme    | `~/.local/share/color-schemes/NeonDistrict.colors`  |
| Plasma style     | `~/.local/share/plasma/desktoptheme/NeonDistrict`   |
| Global theme     | `~/.local/share/plasma/look-and-feel/com.coex.neondistrict` |
| Splash screen    | inside the global theme (`contents/splash`)         |
| Kvantum theme    | `~/.config/Kvantum/NeonDistrict` *(not `~/.local/share` — see below)* |
| Icon theme       | `~/.local/share/icons/NeonDistrict`                 |
| Wallpapers       | `~/.local/share/wallpapers/NeonDistrict`            |
| Konsole          | `~/.local/share/konsole/NeonDistrict.{colorscheme,profile}` |
| Fonts            | Exo 2 (UI), JetBrains Mono (fixed)                  |

`install-system.sh` additionally mirrors the colour scheme, Plasma style,
wallpaper and global theme into `/usr/share`, and points the plasmalogin
greeter at them so the login screen matches.

## Generators

* `build/gen_wallpaper.py` — procedural 4K skyline. Layers are drawn far to
  near with a haze veil between them, so distant towers lose contrast and
  shift toward the sky colour. Bloom is a stack of four blur radii; a single
  radius gives a hard-edged glow.
* `build/gen_theme.py` — colour scheme, Plasma style, Konsole, wallpaper
  package, global theme and splash.
* `build/gen_kvantum.py` — re-maps *all* of KvArcDark's colours through one
  rule set (neutrals onto our dark ramp, chromatic families snapped to the
  palette hue with the same meaning). Relative lightness is preserved, so
  every bevel and hover state the original drew still reads correctly.
* `build/gen_icons.py` — recolours breeze-dark by exact hex, plus a narrow
  hue-window catch-all for Breeze blues. Colours outside those rules are left
  alone so vendor logos inside app icons are not mangled.

Kvantum shapes are a mix of `<path>` and `<rect>`, attribute order varies, and
a few inherit their fill from a parent group instead of carrying one. The
selection retint matches whole tags by `id` and writes the fill wherever it
actually lives — editing `style` when present, otherwise the `fill` attribute,
otherwise injecting one. An order-dependent regex silently missed a third of
the elements.

The submenu arrow on a selected row is a `<use>` ref to one shared arrow group
whose fill sits on the group, so it cannot be tinted through the `<use>`.
`add_selected_arrow()` clones that group in the selected text colour and
repoints only the menu's two focused arrows at the clone, leaving the other
seven arrows in the theme untouched.

## GTK and non-Qt apps

Kvantum styles Qt only. GTK apps read the palette through breeze-gtk, which
maps kdeglobals into `~/.config/gtk-{3,4}.0/colors.css`. Two mappings there are
actively hostile to an accent-coloured scheme:

* `menubar > menuitem:hover` is styled `background-color:
  theme_button_decoration_focus` with `color: theme_button_foreground_active`.
  Both resolve to the accent here, so the menubar label rendered **invisible**
  (cyan on cyan).
* `theme_hovering_selected_bg_color` comes from `Colors:Selection`
  `DecorationHover`. If that is the raw accent it pairs with neon selection
  text and collides the same way. It is now `SEL_HOVER`, a lighter plate.

`gen_theme.py` emits `gtk/neon-district.css`, installed into both GTK
directories and pulled in from `gtk.css`, which restates those rules with the
dark plate, neon left edge and neon text. It is loaded as the *user*
stylesheet, which outranks the theme. Breeze also draws a 1px accent border on
GTK4 `modelbutton:hover`; the overlay clears it so the left edge is the only
marker, matching Qt.

`gtk.css` is regenerated by kde-gtk-config on every colour-scheme change, which
drops the import line — `install.sh` re-adds it idempotently, so re-run it if
GTK apps ever revert.

**Not fixable this way:** Electron and Chromium apps draw their own menus and
only sample a few GTK colours, so they follow the palette but not the shape.
Flatpak apps are sandboxed; `install.sh` grants them read access to the host
GTK config, which is the most that can be done from outside the sandbox.

## Findings worth remembering

* **KDE rewrites icon stylesheets at load time, so recolouring them statically
  is not enough.** Breeze paints folder bodies with `class="ColorScheme-Accent"`
  and `fill:currentColor`, and KIconLoader *replaces* the embedded
  `<style id="current-color-scheme">` block when the icon is loaded. A
  statically recoloured stylesheet therefore looks correct in `rsvg-convert`
  and wrong in Plasma — folders took the runtime accent, which resolves to the
  **selection background**, so the dark selection plate turned every folder
  into a dark slab. Setting `AccentColor` does not override it. `gen_icons.py`
  now bakes the fill in and drops the class (772 elements across 704 files),
  removing the `currentColor` hook. `ColorScheme-Text` is deliberately left
  dynamic so symbolic icons still invert on selected rows.
* **A hue that cannot reach a luminance vividly will go pastel to get there.**
  Preserving Breeze's source luminance kept violet folders correct by the rules
  but visibly lavender, because violet has to desaturate toward white to reach
  it where cyan and orange stay saturated. `icon_lum_scales` (and
  `icon_sat_scales`) tune one family for one variant -- violet scales its
  primary family to 0.52. This is the same trade as `sel_lum_scale`: with dark
  hues you move the *other* side of the pair rather than fight the gamut.

* **Hues are not equally bright, and that breaks naive re-colouring twice
  over.** Holding HSL lightness while changing hue destroys contrast (cyan is
  ~2x as luminous as orange at the same lightness). But holding *luminance*
  while changing hue is also wrong when the target hue is naturally brighter:
  re-hueing Breeze's amber to yellow at amber's luminance produced an olive
  warning triangle. `_BREEZE_FAMILIES` therefore carries a saturation
  multiplier, a luminance scale and a cap per family.
* **A recolour table full of literals is a variant bug waiting to happen.**
  `gen_icons.py` originally hardcoded the Breeze-blue mappings as cyan hexes,
  so the ember variant shipped **cyan folders** while its hue-window catch-all
  produced orange -- a half-and-half icon set. The semantic families had the
  same problem: warning icons stayed amber and collided with ember's orange
  primary. All five families now derive from the palette; `cyan` pins its
  approved values in `icon_overrides`.
* **Warm hues need a desaturated selection plate.** The plate sits at a fixed
  low luminance; at cyan's saturation a warm hue there reads as brown mud, so
  variants carry `sel_sat_scale`.

* **Re-hueing a colour must preserve relative luminance, not HSL lightness.**
  Cyan at HSL lightness 0.60 is more than twice as luminous as blue at the
  same value. Mapping Arc's `#5294e2` highlight to cyan on lightness alone
  produced `#2DEAFF`, dropping white-text contrast from 3.14:1 to **1.47:1** —
  unreadable menu highlights. `gen_kvantum.py` now solves for the lightness
  whose WCAG luminance matches the source, and scales the cyan family down to
  clear 4.5:1.
* **Do not set `AccentColor` in kdeglobals.** Plasma treats it as an override
  and regenerates the entire `Colors:Selection` group from it, ignoring the
  scheme's own values and picking its own contrasting text colour. That made
  Plasma highlight with dark text while Kvantum used light text on a different
  cyan. With no accent key set, the scheme's `Selection`, `DecorationFocus`
  (neon cyan) and `DecorationHover` (magenta) are all honoured verbatim, and
  Plasma and Qt apps highlight identically.

* **Kvantum resolves user themes under `$XDG_CONFIG_HOME/Kvantum`**, not
  `~/.local/share/Kvantum`. Installing only to the data dir fails silently and
  falls back to Kvantum's grey built-in theme.
* **Breeze draws the titlebar from the `Colors:Window` group**, not from `[WM]`
  or `Colors:Header` — verified by sampling rendered pixels. `[WM]` is still
  written because other decorations read it.
* **Panel opacity lives in plasmashell's own config**, which it rewrites on
  exit. It has to be written while plasmashell is stopped.
* `plasma-apply-colorscheme` refuses to reapply a scheme that is already
  active, so editing the `.colors` file in place needs a bounce through
  another scheme to take effect.

## Reverting

```sh
~/.local/share/neon-district/uninstall.sh          # user-level
sudo ~/.local/share/neon-district/uninstall-system.sh   # login screen + /usr/share
```

`uninstall.sh` restores the Plasma configs captured in `backup/` at install
time. The greeter's original config is kept in
`/var/lib/plasmalogin/.neon-district-backup-*`.

Fonts and packages are left installed; remove them with:

```sh
sudo dnf remove kvantum kvantum-qt6 jetbrains-mono-fonts \
                ndiscover-exo-2-fonts cascadia-mono-nf-fonts
```

## Attribution

Only generator source lives in this repository -- no derived artwork. The build
reads themes already installed on the system and writes its output to `dist/`,
which is gitignored.

* The Kvantum theme is derived at build time from **KvArcDark** by Tsu Jan
  (shipped with Kvantum), re-coloured through the palette.
* The icon theme is derived at build time from **Breeze** icons by the KDE
  community (LGPL-3.0-or-later).
* Fonts: **Exo 2** (Natanael Gama) and **JetBrains Mono** (JetBrains), both
  under the SIL Open Font License and installed from distribution packages.

Generated output inherits the licence of whatever it was derived from. The
generator code in this repository is MIT (see `LICENSE`).
