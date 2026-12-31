# puts the game page into the branch behind the link: only the game, nothing else of the repository
set -e; cd /home/user/what-if-videos; O=/home/user/work/online/what-if-videos; rm -rf $O; mkdir -p $O; cp -rL /home/user/work/game/web/. $O/; cp lobby-simulation/game/CREDITS.md $O/; touch $O/.nojekyll
python3 /home/user/work/game/hold.py $O ${HOLD-noise}  # a case is not shown before its texts are approved; HOLD= (empty) shows everything
if grep -rlE "sk-ant-[A-Za-z0-9]{8}|gmail\.com|desye" $O --include=*.js --include=*.html --include=*.json | grep -v "lib/anthropic.js\|lib/vosk.js"; then echo "something private inside"; exit 1; fi
[ "$2" = test ] && exit 0
git fetch -q origin gh-pages; P=$(git rev-parse FETCH_HEAD); export GIT_INDEX_FILE=/tmp/pages.idx; rm -f $GIT_INDEX_FILE; git --work-tree=$O add -A .; T=$(git write-tree); unset GIT_INDEX_FILE
C=$(printf "$1\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01P5Hf88bvHvoGKfoBFUSNry\n" | git commit-tree $T -p $P); echo "$(git ls-tree -r --name-only $C | wc -l) files, $(git ls-tree -r -l $C | awk '{s+=$4} END {printf "%.0f", s/1e6}') MB, videos: $(git ls-tree -r --name-only $C | grep -c mp4 || true)"; timeout 100 git push -q origin $C:refs/heads/gh-pages 2>&1 | grep -v "^remote" || true; git ls-remote --heads origin gh-pages; echo $C
