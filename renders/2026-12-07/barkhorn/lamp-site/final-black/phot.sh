#!/bin/bash
# The photometry rerun, inside black (the coordinator, 2026-12-07 22:42): every Hemisphere colour with the FINAL lamp
# and the default pours (the owner's, 2026-11-21; what the masters use). Same method as 2026-11-16 final-mix G4:
# launch/isphere.py (lm, BOUNCES=64, 128 spp) and LUXPROBE (the table 0.5 m below the rim, paper #9A9A9A,
# LUX_SPAN=1.4, 256 spp; LUXPTS: centre, 0.3 m, 0.6 m). One colour per job: ONLY=<tint> phot.sh.
[ -n "$ONLY" ] || { echo "ONLY=<tint> required"; exit 2; }
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions; mkdir -p $D/photometry
FINAL=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=0 CLEAR_BOND=1 SWEEP_TOP=5)
S=/tmp/claude-0/-home-user-earf/e73bd455-48f8-5f69-9a3b-fa1e22e4e1e9/scratchpad
for kv in red:ember orange:dust amber:acid green:poison blue:ice violet:haze ice:fog black:smoke; do k=${kv%%:*}; n=${kv##*:}
  [ "$ONLY" = "$n" ] || continue; o=$D/photometry/$n.txt; [ -s $o ] && { echo "$n done"; continue; }
  { echo "hemisphere $n: $(env "${FINAL[@]}" BOUNCES=64 FRAME=dome-$k SPP=128 python3.11 launch/isphere.py 2>&1 | grep ISPHERE)"
    echo "hemisphere $n: $(env "${FINAL[@]}" PAPER='#9A9A9A' LUX_SPAN=1.4 LUXPROBE=$S/lux-$n.exr python3.11 lamp_site.py dome-$k --samples 256 2>&1 | grep -E '^LUX')"
  } > $o.tmp && mv $o.tmp $o; cat $o
done
echo "PHOT-END $ONLY $(date -u +%T)"
