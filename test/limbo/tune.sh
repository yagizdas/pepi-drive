#!/bin/zsh
# tune.sh out.txt '{..}' '{..}' ...: the human pilot on several tunings, four at a time
cd ${0:h}; o=$1; shift; : > $o; for a in "$@"; do node human.mjs "$a" ${N:-168} ${SEED:-1} >> $o & while (( $(jobs -r | wc -l) >= 4 )); do sleep 1; done; done; wait
