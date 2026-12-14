#!/bin/bash
# board.sh OUT_DIR : each rough with a side panel naming its references (IDs and URLs only, no reference images)
set -e
O=$1; R=/tmp/claude-0/-home-user-earf/e9eacb03-86e9-502d-ab9f-ed75453cbf0d/scratchpad/rooms3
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
mk() {  # name title body
  convert -size 620x640 -background '#1B1A19' -fill '#EDE7DC' -font DejaVu-Sans -pointsize 12 caption:"$2\n\n$3" $R/out/$1-panel.png
  convert $R/out/$1.png $R/out/$1-panel.png +append -quality 92 $O/$1-board.jpg
}
mk w1 "W1  Speakers' room by evening: the hero wall  (rough, 48 spp, 960 x 640)" "Mix: layout $S1

shell $S2

life $S3
$S4

density $S5

Light: woven lamp 350 lm 2400 K (by the window, out of frame left), salt lamp 20 lm 2200 K on the console, a candle (12 lm) on the table, the dusk at the window. No lamp beside a speaker.
Tropos in Ember; Mantle as live (fa0c3a65)."
mk w2 "W2  Speakers' room by evening: toward the window  (rough, 48 spp, 960 x 640)" "Mix: shell and evening $S2

layout $S1

life $S3

Light: the woven lamp (left) and its weave, the salt lamp (right), the leaded window's last light. Tropos in Ember."
mk k1 "K1  The Core's corner by night  (rough, 48 spp, 960 x 640)   Core in Fog" "Mix: layout $C4

wall $C1

window $C3

cabinet $C5

Light: the Core is the only lamp (200 lm, Fog's LED at 2700 K); exposure set for it. The window's deep-blue night only for shape. No floor lamp, no candles."
mk k2 "K2  The Core's corner by night: the Core and its shadows  (rough, 48 spp)   Core in Fog" "Mix: $C2

$C1

Light: the Core alone, the plant's leaves and the twigs' shadows on the wall."
