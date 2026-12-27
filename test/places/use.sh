#!/bin/sh
# test/places/use.sh outdir [water power locks events fire]     every part in a browser of its own, four at a time
d=$(cd "$(dirname "$0")" && pwd); o=$1; shift; [ $# -gt 0 ] || set -- water power locks events fire; n=0
for w in "$@"; do mkdir -p "$o/$w"; t=$(mktemp -t use); { echo "window.EDGE = 1; P.G.edge.push(4e6); const WHAT = '$w';"; cat "$d/_real.js" "$d/use.js"; } > "$t"; node "$d/../shot.mjs" "$t" "$o/$w" > "$o/$w.log" 2>&1 & n=$((n + 1)); [ $((n % 4)) = 0 ] && wait; done; wait
for w in "$@"; do echo "== $w"; grep -v '^shot\|MB$' "$o/$w.log" | cut -c1-600; done
