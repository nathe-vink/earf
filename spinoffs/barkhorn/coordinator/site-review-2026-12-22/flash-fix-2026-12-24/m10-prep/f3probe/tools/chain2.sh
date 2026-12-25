#!/bin/bash
# f3probe: batches after A, one after the other (one browser at a time): B glide (desktop), C reduced motion,
# V2S extra fade runs, D timing runs (no video).
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
while pgrep -f "batch95.sh $E/runs/A" > /dev/null; do sleep 3; done
VARS="V0 V1 V2 V3 V2S" $E/tools/batch95b.sh $E/runs/B 4 0 d-core:glide d-hemi:glide > $E/logs/batchB_glide.log 2>&1
VARS="V0 V1 V2 V3 V2S" $E/tools/batch95b.sh $E/runs/C 4 0 d-core:rm d-hemi:rm p-core:rm p-mant:rm p-trop:rm > $E/logs/batchC_rm.log 2>&1
VARS="V2S" $E/tools/batch95b.sh $E/runs/A 4 0 d-core:fade d-hemi:fade p-core:fade p-mant:fade p-trop:fade > $E/logs/batchA2_fade_V2S.log 2>&1
VARS="V0 V1 V2 V3 V2S" $E/tools/batch95b.sh $E/runs/D 4 0 d-core:time d-hemi:time p-core:time p-mant:time p-trop:time > $E/logs/batchD_time.log 2>&1
echo CHAIN2-DONE $(date +%T)
