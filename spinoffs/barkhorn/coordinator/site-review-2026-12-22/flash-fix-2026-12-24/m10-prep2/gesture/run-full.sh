#!/bin/bash
# run-full.sh <run number>: the full gesture-mode set on M7C (tree17) then M9 (tree22), one browser at a time.
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e96/gesture
S=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad
N=$1
echo "$$ bash run-full.sh run $N (started $(date -u +%H:%M:%S); exits by itself)" >> $E/pids.txt
cd $E
for T in m7c:tree17 m9:tree22; do
  name=${T%%:*}; tree=${T##*:}
  while [ "$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)" -ge 3 ]; do echo "load $(cut -d' ' -f1 /proc/loadavg), waiting"; sleep 20; done
  uptime
  node oracle-g.js --tree $S/gate/$tree/spinoffs/barkhorn/site --port 8981 --emu $E/emu-g.js,$S/e95/oracle/emu.js \
    --repro $S/e95/oracle/res-m9-final.json --out $E/res-$name-run$N.json --label $name-run$N
done
echo "run $N done $(date -u +%H:%M:%S)"
