#!/bin/sh
# test/places/stress.sh outdir ["window.TYPES = ['motel']"]     four browsers share the work
d=$(cd "$(dirname "$0")" && pwd); for i in 0 1 2 3; do mkdir -p "$1/$i"; t=$(mktemp -t stress); { echo "window.EDGE = 1; P.G.edge.push(4e6); const PART = [$i, 4]; $2"; cat "$d/_real.js" "$d/stress.js"; } > "$t"; node "$d/../shot.mjs" "$t" "$1/$i" 2>&1 | grep -v 'GL_INV\|MB$\|^shot\|^    at' | cut -c1-500 | head -40 & done; wait
