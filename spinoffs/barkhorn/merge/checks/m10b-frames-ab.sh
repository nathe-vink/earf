#!/bin/bash
# M10b dark-frame A/B, the picture box frame by frame on real frames (Xvfb, x11grab 60 fps lossless): desktop Core ice > fog
# at scroll 300 with a glide through the commit (MODE=cut), variants interleaved, N rounds. Then m10-frames2.py per run.
S=/tmp/claude-0/-home-user-earf/9d1b4778-3fb4-5d92-a4f6-0ec2b0af01dc/scratchpad; N=${N:-10}; OUT=${OUT:-$S/m10b/fr}
cd $S/c7
for i in $(seq 1 $N); do for v in M10b:8851 D:8852 AD:8853 M7C:8824 M9:8825; do n=${v%%:*}; p=${v##*:}
  OUT=$OUT/$n-$i PORT=$p MODE=cut PIECE=core FROM=ice TO=fog SY=300 xvfb-run -a -s "-screen 0 1400x1600x24" node m10-frames.cjs > /dev/null 2>&1 || echo "fail $n $i"
done; done
