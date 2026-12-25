#!/bin/bash
# f3probe: more click-during-hold runs (3 of 5 first runs got no click event at all): V1/V3 (hold) against V0/V2
# (no hold, the click lands in the running fade), same cold setup (target pictures held 700 ms), pointer/mouse up logged.
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
while pgrep -f "$E/tools/chain3.sh" > /dev/null; do sleep 3; done
{ echo "HOLDCLICK2 $(date +%T)"; uptime
  for spec in "8965 V0 smoke 40" "8966 V1 smoke 50" "8967 V2 smoke 60" "8968 V3 smoke 40" "8965 V0 smoke 70" "8966 V1 smoke 70" "8967 V2 smoke 70" "8968 V3 smoke 90" \
              "8965 V0 light 60" "8966 V1 light 80" "8965 V0 smoke 100" "8966 V1 smoke 120"; do set -- $spec
    for w in 1 2 3 4; do l=$(cut -d" " -f1 /proc/loadavg); awk -v l="$l" 'BEGIN{exit !(l>4.5)}' && sleep 5 || break; done
    timeout 90 node $E/tools/rec95.js http://127.0.0.1:$1 $E/runs/E2 "$2-holdclick-$3-$4" d-hemi holdclick $3 $4 2>&1 | tail -1 | cut -c1-200; done
  echo "HOLDCLICK2-DONE $(date +%T)"; } > $E/logs/holdclick2.log 2>&1
echo CHAIN4-DONE $(date +%T)
