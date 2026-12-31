# xr.sh <case> <test.js> [seconds]
S=/tmp/claude-0/s/930610329952/scratchpad; cd /home/user/work; INIT=npm/node_modules/iwer/build/iwer.min.js,$S/${XI:-xrinitc}.js,$S/lib.js timeout ${3:-70} node game/page.mjs "game/web/index.html?case=$1" "$(cat $S/$2.js)" 700 500 > $S/$2.txt 2>&1; echo "== $2"; grep -v "404\|walk: missing" $S/$2.txt | cut -c1-2600
