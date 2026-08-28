#!/usr/bin/env bash
# Regenerate every Neon District asset for one variant (default: the active one).
#   ./build.sh            build the active variant
#   ./build.sh ember      build a specific variant
#   ./build.sh --all      build every variant
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

variants() { python3 -c "import palette; print(' '.join(sorted(palette.VARIANTS)))" 2>/dev/null; }

if [ "${1:-}" = "--all" ]; then
    for v in $(ND_VARIANT=cyan variants); do "$0" "$v"; done
    exit 0
fi

V="${1:-$(cat active 2>/dev/null || echo cyan)}"
export ND_VARIANT="$V"
NAME=$(python3 -c "import palette; print(palette.NAME)")
echo "==> building $NAME ($V)"

mkdir -p "assets/$V"
python3 build/gen_wallpaper.py "$ROOT/assets/$V"
python3 build/gen_theme.py
python3 build/gen_kvantum.py
python3 build/gen_icons.py
python3 build/gen_swatch.py "assets/$V/swatch.png"
echo "build complete: $V"
