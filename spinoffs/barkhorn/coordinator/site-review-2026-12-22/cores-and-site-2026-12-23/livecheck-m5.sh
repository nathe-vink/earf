#!/bin/bash
# Check www.earf.world serves the M5 tree (gate/tree13) byte for byte, with noindex kept.
G=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/gate
T=$G/tree13/spinoffs/barkhorn/site
B=https://www.earf.world
ok=0; bad=0
chk(){ if [ "$1" = "1" ]; then echo "ok   $2"; ok=$((ok+1)); else echo "BAD  $2"; bad=$((bad+1)); fi; }
for pair in "/:index.html" "/tropos/acid:tropos/acid.html" "/tropos/ember:tropos/ember.html" "/tropos/fog:tropos/fog.html" "/hemisphere/ember:hemisphere/ember.html" "/hemisphere/smoke:hemisphere/smoke.html" "/core/ember:core/ember.html" "/core/smoke:core/smoke.html" "/mantle/ember:mantle/ember.html" "/contact:contact.html" "/s/core-dust:s/core-dust.html"; do
  u=${pair%%:*}; f=${pair##*:}
  live=$(curl -s --max-time 40 "$B$u" | sha256sum | cut -c1-16); want=$(sha256sum "$T/$f" | cut -c1-16)
  chk $([ "$live" = "$want" ] && echo 1 || echo 0) "$u equals the tree's $f ($live vs $want)"
done
for f in img/rc/core-ember.webp img/rc/core-smoke-unlit.webp img/rc/hemisphere-ember-unlit.webp img/rc/tile-core-haze.webp img/rc/card-core-fog.jpg robots.txt; do
  live=$(curl -s --max-time 40 "$B/$f" | sha256sum | cut -c1-16); want=$(sha256sum "$T/$f" | cut -c1-16)
  chk $([ "$live" = "$want" ] && echo 1 || echo 0) "/$f equals the tree's ($live vs $want)"
done
css=$(grep -o '/assets/site.css?v=[0-9a-f]*' $T/index.html | head -1)
live=$(curl -s --max-time 40 "$B$css" | sha256sum | cut -c1-16); want=$(sha256sum "$T/assets/site.css" | cut -c1-16)
chk $([ "$live" = "$want" ] && echo 1 || echo 0) "$css equals the tree's site.css"
H=$(curl -s --max-time 30 "$B/")
chk $(echo "$H" | grep -c 'noindex' | awk '{print ($1>0)?1:0}') "home still has the noindex meta"
xr=$(curl -s -o /dev/null -D - --max-time 30 "$B/" | grep -i '^x-robots-tag' | tr -d '\r')
chk $(echo "$xr" | grep -qi 'noindex' && echo 1 || echo 0) "X-Robots-Tag header: $xr"
code=$(curl -s -o /tmp/earf404.html --max-time 30 -w '%{http_code}' "$B/no-such-page"); chk $([ "$code" = 404 ] && echo 1 || echo 0) "404 page answers 404 ($code)"
for r in /colors/acid /tropos /lighting /core; do
  code=$(curl -s -o /dev/null --max-time 30 -w '%{http_code} %{redirect_url}' "$B$r"); chk $(echo "$code" | grep -qE '^30[1278]' && echo 1 || echo 0) "$r redirects ($code)"
done
echo "RESULT ok=$ok bad=$bad"
