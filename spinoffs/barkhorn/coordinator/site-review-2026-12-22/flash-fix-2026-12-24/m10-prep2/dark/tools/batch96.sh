#!/bin/bash
# e96/dark main batch: rec96.js runs, one browser at a time, variants interleaved run by run (V0 V2 V2S M7C, then the next).
# Rounds r = R0..R1-1: glide d-core and glide d-hemi for each variant (warm); every 3rd round (r % 3 == 0) also a cold glide
# on d-core (gcold: the target colour never opened before) and a warm fade on d-core (pointer stays on the chip; for M7C a
# plain cut) for each variant, so these 8 + 8 per variant are spread over the whole batch.
# Load: before the batch wait while the 1-min load > 3; before every run wait while it is > 2.5 (cap 600 s, then go on and
# say so); the load is logged before every run (rec96 also stores it at start, press and end).
# A recording with any frame step outside 8-25 ms (ffprobe) is moved to <tag>-gapN and recorded again (up to 4 tries).
# Resumable: a run whose meta.json exists with 0 gaps is skipped.
# usage: batch96.sh <R0> <R1>
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e96/dark
R0=$1; R1=$2
declare -A PORT=( [V0]=9011 [V2]=9012 [V2S]=9013 [M7C]=9014 )
VARS=${VARS:-"V0 V2 V2S M7C"}
lavg() { cut -d" " -f1 /proc/loadavg; }
waitload() { local lim=$1 cap=$2 w=0 l; while :; do l=$(lavg); if awk -v l="$l" -v m="$lim" 'BEGIN{exit !(l>m)}'; then if [ "$cap" -gt 0 ] && [ $w -ge "$cap" ]; then echo "LOADCAP load $l > $lim after ${w}s, going on"; break; fi; [ $((w % 30)) = 0 ] && echo "load $l > $lim, waiting ($(date +%T))"; sleep 5; w=$((w+5)); else break; fi; done; }
one() {   # one() <outdir> <variant> <case> <mode> <idx>
  local OUT=$1 v=$2 c=$3 mode=$4 r=$5 tag try g
  tag="$v-$c-$mode-$r"; mkdir -p "$OUT"
  if [ -f "$OUT/$tag/meta.json" ] && [ "$(/usr/bin/python3 -I -c "import json,sys;print(len(json.load(open(sys.argv[1])).get('gaps',[1])))" "$OUT/$tag/meta.json")" = "0" ]; then echo "$tag exists, skipped"; return; fi
  for try in 1 2 3 4; do
    waitload 2.5 600
    echo "RUN $tag try $try $(date +%T) loadavg $(cat /proc/loadavg)"
    rm -rf "$OUT/$tag"
    timeout 90 node "$E/tools/rec96.js" "http://127.0.0.1:${PORT[$v]}" "$OUT" "$tag" "$c" "$mode" 2>&1 | tail -2 | cut -c1-700
    if [ ! -f "$OUT/$tag/meta.json" ]; then echo "$tag try $try: no meta"; continue; fi
    g=$(/usr/bin/python3 -I -c "import json,sys;print(len(json.load(open(sys.argv[1])).get('gaps',[1])))" "$OUT/$tag/meta.json")
    if [ "$g" = "0" ]; then break; fi
    echo "$tag try $try: $g gaps, re-recording"; rm -rf "$OUT/$tag-gap$try"; mv "$OUT/$tag" "$OUT/$tag-gap$try"
  done
}
echo "BATCH $(date +%T) rounds $R0..$((R1-1)) vars $VARS"; uptime; waitload 3 0; uptime
for ((r=R0; r<R1; r++)); do
  for c in d-core d-hemi; do for v in $VARS; do one "$E/runs/G" $v $c glide $r; done; done
  if [ $((r % 3)) = 0 ]; then k=$((r / 3))
    for v in $VARS; do one "$E/runs/C" $v d-core gcold $k; done
    for v in $VARS; do one "$E/runs/F" $v d-core fade $k; done
  fi
  echo "ROUND $r done $(date +%T) $(uptime)"
done
echo "BATCH-DONE $(date +%T)"; uptime
