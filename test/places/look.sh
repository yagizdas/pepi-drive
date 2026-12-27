#!/bin/sh
# test/places/look.sh outdir "[['motel','','.42'],['filling','nest',.95,['front']]]"   pictures of places, glued into outdir/all.png (needs python3 with PIL)
d=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -t look); { echo "window.EDGE = 1; P.G.edge.push(4e6);"; cat "$d/_real.js"; echo "const LOOK = $2;"; cat "$d/look.js"; } > "$t"; rm -f "$1"/*.png; node "$d/../shot.mjs" "$t" "$1" 2>&1 | grep -v '^shot\|MB$' | cut -c1-300 | sort | uniq -c | head -20
cd "$1" && python3 -I -c "import glob;from PIL import Image
f=sorted(glob.glob('[0-9]*.png'));c=${COLS:-3};W,H=${W:-640},${H:-360};im=Image.new('RGB',(W*c,H*-(-len(f)//c)))
for i,p in enumerate(f): im.paste(Image.open(p).convert('RGB').resize((W,H)),(i%c*W,i//c*H))
im.save('all.png')"
