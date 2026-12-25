#!/bin/bash
# f3probe: a fair timing check of V2S against V0 and V2 in the fade (interleaved run by run; the first V2S fade runs were
# recorded later in a busier period), 2 runs per case.
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
while pgrep -f "$E/tools/chain4.sh" > /dev/null; do sleep 3; done
VARS="V0 V2 V2S" $E/tools/batch95b.sh $E/runs/A3 2 10 d-core:fade d-hemi:fade p-core:fade p-mant:fade p-trop:fade > $E/logs/batchA3_fade_V0V2V2S.log 2>&1
echo CHAIN5-DONE $(date +%T)
