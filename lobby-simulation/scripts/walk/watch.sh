# puts every finished picture into the game; when a room is complete, its own colours too
cd /home/user/work
while true; do for k in e m n; do [ -d walk/$k ] || continue; a=$(ls walk/$k/w*.exr 2>/dev/null | wc -l); b=$(ls game/web/data/walk/$k/w*.webp 2>/dev/null | wc -l); [ $a -gt $b ] && nice venv-bpy/bin/python walk/pack_pics.py $k; [ $a = 12 ] && [ ! -f walk/$k/colours ] && [ $(ls game/web/data/walk/$k/w*.webp | wc -l) = 12 ] && nice venv-omni/bin/python walk/colors.py $k && touch walk/$k/colours && echo "ROOM $k READY"; done
[ -f walk/n/colours ] && break; sleep 30; done
