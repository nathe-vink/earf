#!/bin/bash
# f3probe: after chain2. More glide runs (dark frames in dropped cuts: is the rate different with sync decode?), the
# V1/V3 click-during-hold check, and the first-visit request comparison (f). One browser at a time.
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
while pgrep -f "$E/tools/chain2.sh" > /dev/null; do sleep 3; done
VARS="V0 V1 V2 V3 V2S" $E/tools/batch95b.sh $E/runs/B 4 4 d-core:glide d-hemi:glide > $E/logs/batchB2_glide.log 2>&1
{ echo "HOLDCLICK $(date +%T)"; uptime
  for spec in "8966 V1 smoke 40" "8966 V1 smoke 70" "8966 V1 ember 100" "8968 V3 smoke 60" "8966 V1 light 60"; do set -- $spec
    for w in 1 2 3 4; do l=$(cut -d" " -f1 /proc/loadavg); awk -v l="$l" 'BEGIN{exit !(l>4.5)}' && sleep 5 || break; done
    timeout 90 node $E/tools/rec95.js http://127.0.0.1:$1 $E/runs/E "$2-holdclick-$3-$4" d-hemi holdclick $3 $4 2>&1 | tail -2; done
  echo "HOLDCLICK-DONE $(date +%T)"; } > $E/logs/holdclick.log 2>&1
{ echo "REQS $(date +%T)"; uptime; cd $E/tools && timeout 900 node reqs95.js $E/logs/reqs.json V0=http://127.0.0.1:8965 V2=http://127.0.0.1:8967 V3=http://127.0.0.1:8968 V2S=http://127.0.0.1:8969; echo "REQS-DONE $(date +%T)"; } > $E/logs/reqs.log 2>&1
echo CHAIN3-DONE $(date +%T)
