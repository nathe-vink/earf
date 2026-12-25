#!/bin/bash
# f3probe batch: rec95.js runs, variants interleaved run by run (V0 V1 V2 V3, then the next run), one browser at a time.
# Load wait (1-min load <= 3) before the batch, <= 4.5 (max 20 s) before each run; a recording with any timestamp step
# outside 8-25 ms is moved to <tag>-gapN and re-recorded (3 tries).
# usage: batch95.sh <outdir> <runs> <first-run-index> case:mode ...
OUT=$1; N=$2; R0=$3; shift 3
T=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
declare -A PORT=( [V0]=8965 [V1]=8966 [V2]=8967 [V3]=8968 [V2S]=8969 )
VARS=${VARS:-"V0 V1 V2 V3"}
waitload() { local lim=$1 cap=$2 w=0 l; while :; do l=$(cut -d" " -f1 /proc/loadavg); if awk -v l="$l" -v m="$lim" 'BEGIN{exit !(l>m)}'; then if [ "$cap" -gt 0 ] && [ $w -ge "$cap" ]; then echo "load $l > $lim after ${w}s, going on"; break; fi; echo "load $l > $lim, waiting"; sleep 5; w=$((w+5)); else break; fi; done; }
echo "BATCH $(date +%T) $*"; uptime; waitload 3 0; uptime
for cm in "$@"; do c=${cm%%:*}; mode=${cm##*:}
  for ((r=R0; r<R0+N; r++)); do for v in $VARS; do
    tag="$v-$c-$mode-$r"
    for try in 1 2 3; do
      waitload 4.5 20
      rm -rf "$OUT/$tag"
      timeout 90 node "$T/rec95.js" "http://127.0.0.1:${PORT[$v]}" "$OUT" "$tag" "$c" "$mode" 2>&1 | tail -2
      if [ ! -f "$OUT/$tag/meta.json" ]; then echo "$tag try $try: no meta"; continue; fi
      [ "$mode" = time ] && break
      g=$(/usr/bin/python3 -I -c "import json,sys;print(len(json.load(open(sys.argv[1])).get('gaps',[1])))" "$OUT/$tag/meta.json")
      if [ "$g" = "0" ]; then break; fi
      echo "$tag try $try: $g gaps, re-recording"; rm -rf "$OUT/$tag-gap$try"; mv "$OUT/$tag" "$OUT/$tag-gap$try"
    done
  done; done
done
echo "BATCH-DONE $(date +%T)"; uptime
