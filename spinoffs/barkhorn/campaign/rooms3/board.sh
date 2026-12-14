#!/bin/bash
# board.sh OUT_DIR [SRC_DIR] : each rough with a side panel naming its references (IDs and URLs only, no reference images)
set -e
O=$1; R=${2:-/tmp/claude-0/-home-user-earf/e9eacb03-86e9-502d-ab9f-ed75453cbf0d/scratchpad/rooms3/out}
S1="S1 Copenhagen record wall by day  resistormag.com/features/jazz-kissa-at-home/"
S2="S2 Evening rugs and stained glass  resistormag.com/features/listening-space-markus-driessen-north-rhine-westphalia-germany/"
S3="S3 Night listening bar at home  resistormag.com/features/listening-space-eddie-oloughlin-sydney-australia/"
S4="S4 Tokyo flat with big horns  resistormag.com/features/mikio-hasui-renaissance-hifi-for-a-new-age/"
S5="S5 1990s Tokyo gadget den (density only)  apartamentomagazine.com/archive/kyoichi-tsuzukis-tokyo-style-1993"
C1="C1 Amber bookcase wall, one lamp  roomclip.jp/photo/U6KW"
C2="C2 Bare glow and leaf shadows  roomclip.jp/photo/CPS4"
C3="C3 Warm lamp, blue night window  roomclip.jp/photo/aWiX"
C4="C4 Rattan armchair nook  roomclip.jp/photo/MeZe"
C5="C5 Listening corner in amber  roomclip.jp/photo/YRmE"
LIGHT_W="Light (real practicals): a woven lamp by the window 600 lm 2400 K, a linen-shaded lamp on the console 500 lm 2500 K, a pleated floor lamp 800 lm 2700 K, a mushroom lamp 250 lm 2700 K on the record wall, an uplight can 300 lm 2700 K on the floor behind each speaker, a salt lamp 20 lm 2200 K and a candle on the table, the dusk at the window. Tropos in Ember, toed in 16 degrees; Mantle as live (fa0c3a65)."
LIGHT_K="Light: the Core is the only lamp (200 lm, Fog's LED at 2700 K); exposure set for it. The window's deep-blue night only for shape. No floor lamp, no candles."
mk() {  # name title body
  convert -size 620x640 -background '#1B1A19' -fill '#EDE7DC' -font DejaVu-Sans -pointsize 12 caption:"$2

$3" $R/$1-panel.png
  convert $R/$1.png $R/$1-panel.png +append -quality 92 $O/$1-board.jpg
}
mk w1 "W1  Speakers' room by evening: the hero wall  (rough, 960 x 640)" "Mix: layout $S1

shell $S2

life $S3
$S4

density $S5

$LIGHT_W"
mk w2 "W2  Speakers' room by evening: the sofa and the window  (rough, 960 x 640)" "Mix: shell and evening $S2

layout $S1

life $S3

$LIGHT_W"
mk k1 "K1  The Core's corner by night  (rough, 960 x 640)   Core in Fog" "Mix: layout $C4

wall $C1

window $C3

cabinet $C5

$LIGHT_K"
mk k2 "K2  The Core and its shadows  (rough, 960 x 640)   Core in Fog" "Mix: $C2

$C1

$LIGHT_K"
