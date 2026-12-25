#!/bin/bash
# f3probe: control for the lost releases: the same press during the transition, cold target, but no request held by CDP Fetch
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
while pgrep -f "$E/tools/chain5.sh" > /dev/null; do sleep 3; done
{ echo "HOLDCLICK3-NOFETCH $(date +%T)"; uptime
  for spec in "8965 V0 smoke 30" "8966 V1 smoke 30" "8965 V0 smoke 60" "8966 V1 smoke 50" "8965 V0 smoke 90" "8966 V1 smoke 70"; do set -- $spec
    for w in 1 2 3 4; do l=$(cut -d" " -f1 /proc/loadavg); awk -v l="$l" 'BEGIN{exit !(l>4.5)}' && sleep 5 || break; done
    NOFETCH=1 timeout 90 node $E/tools/rec95.js http://127.0.0.1:$1 $E/runs/E3 "$2-nofetch-$3-$4" d-hemi holdclick $3 $4 2>&1 | tail -1 | cut -c1-200; done
  echo "HOLDCLICK3-DONE $(date +%T)"; } > $E/logs/holdclick3.log 2>&1
echo CHAIN6-DONE $(date +%T)
