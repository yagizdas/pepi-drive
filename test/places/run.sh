#!/bin/sh
# test/places/run.sh script.js outdir     glues a helper file (KIT=_real.js, or _stand.js with MODS=places) in front of a script and runs test/shot.mjs
d=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -t places); cat "$d/${KIT-_real.js}" "$1" > "$t"; node "$d/../shot.mjs" "$t" "$2"
