#!/bin/bash
# fin.sh NAME...: check each finished master (size, mode, joins, audit) and commit it with its audit; push.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf; R=renders/2026-12-07/barkhorn/lamp-site/final-black; add=()
for n in "$@"; do
  [ -s $D/$n.png ] || { echo "MISSING $n"; continue; }
  python3 -c "
from PIL import Image; import os,sys; p=sys.argv[1]; im=Image.open(p); s=os.path.getsize(p)
print(sys.argv[2], im.size, im.mode, round(s/1e6,2), 'MB', 'OVER 5MB' if s>5e6 else '')" $D/$n.png $n
  awk '/^join/{m=($6>m)?$6:m} END{printf "  joins: worst mean %s levels\n", m}' $D/strips/join-$n.txt 2>/dev/null
  grep -h "HIDDENCAST\|CASTCHECK" $D/audit/$n.txt | sed 's/^/  /'
  grep -q "hidden \[\] no-shadow \[\]" $D/audit/$n.txt && echo "  hidden [] no-shadow []" || echo "  AUDIT NOT CLEAN"
  add+=($R/$n.png $R/audit/$n.txt)
  for x in hemisphere-ember-cutaway hemisphere-ember-cutaway-phone; do [ $n = cutaway-raw ] && [ -s $D/$x.png ] && add+=($R/$x.png); done
done
[ ${#add[@]} -gt 0 ] || exit 1
git add $R/fin.sh "${add[@]}" && git commit -q -m "Final pass, inside black: $*

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01VCPNDaozJgar2mVTSvis3A" && git pull -q --no-rebase origin r32-lamps-final && timeout 120 git push -q -u origin r32-lamps-final
echo "HEAD $(git rev-parse HEAD) remote $(git ls-remote origin r32-lamps-final | cut -f1) $(date -u +%T)"; git status --short
