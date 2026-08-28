#!/usr/bin/env bash
# Switch between Neon District variants, building on demand.
#   ./switch.sh           list variants and show the active one
#   ./switch.sh ember     build if needed, install and apply
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

ACTIVE=$(cat active 2>/dev/null || echo cyan)
LIST=$(ND_VARIANT=cyan python3 -c "
import palette
for k, v in sorted(palette.VARIANTS.items()):
    print('%s\t%s' % (k, v['name']))")

if [ $# -eq 0 ]; then
    printf 'active: %s\n\n' "$ACTIVE"
    printf '%s\n' "$LIST" | while IFS=$'\t' read -r k n; do
        [ "$k" = "$ACTIVE" ] && printf '  * %-8s %s\n' "$k" "$n" \
                             || printf '    %-8s %s\n' "$k" "$n"
    done
    printf '\nusage: ./switch.sh <variant>\n'
    exit 0
fi

V="$1"
printf '%s\n' "$LIST" | cut -f1 | grep -qx "$V" || {
    echo "unknown variant '$V'"; exit 1; }

[ -d "dist/$V" ] || ./build.sh "$V"
./install.sh "$V"
