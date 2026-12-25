#!/bin/bash
# analyze every finished recording without ana.json (or all with -f) under the given run folders, nice 19
E=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe
F=0; [ "$1" = -f ] && { F=1; shift; }
for g in "$@"; do for d in $g; do
  [ -f "$d/cap.mkv" ] && [ -f "$d/meta.json" ] || continue
  case "$d" in *-gap*) continue;; esac
  [ $F = 1 ] || [ ! -f "$d/ana.json" ] || continue
  nice -n 19 /usr/bin/python3 -I $E/tools/ana95.py "$d" | cut -c1-330
done; done
echo ANAALL-DONE $(date +%T)
