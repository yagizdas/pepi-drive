#!/bin/sh
# test/mobs/run.sh sheet outdir   (MODS defaults to the mobs alone)
cd "$(dirname "$0")/../.."; t=$(mktemp -t mobs).js; cat test/mobs/_stage.js "test/mobs/$1.js" > "$t"; MODS="${MODS-mobs}" node test/shot.mjs "$t" "$2"; rm -f "$t"
