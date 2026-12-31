# after the night render: pack, own colours, the same picture checks as for the other two rooms
cd /home/user/work; ROOM=noise WB=1,1,1 venv-bpy/bin/python game/pack_room.py probes front plate extra back lift room | tail -8; venv-omni/bin/python game/fillcolor.py noise/
S=/home/user/work/act/st; cd game
(timeout 110 node page.mjs "game/web/index.html?case=noise" "$(cat truth2.js)" 2640 1760 $S/n_truth.png 2>&1 | grep -v "404\|hidden" | cut -c1-260) &
for k in 12 25; do (INIT=/tmp/d$k.js timeout 110 node page.mjs "game/web/index.html?case=noise" "$(cat edgeall.js)" 2880 1440 $S/n_$k.png 2>&1 | grep -v "404\|hidden" | cut -c1-200) & done
(INIT=/tmp/at3.js timeout 110 node page.mjs "game/web/index.html?case=noise" "$(cat zoomw.js)" 2580 2560 $S/n_wide.png 2>&1 | grep -v "404\|hidden" | cut -c1-200) & wait
