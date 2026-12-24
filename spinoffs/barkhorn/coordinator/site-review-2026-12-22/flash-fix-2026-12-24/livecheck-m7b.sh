#!/bin/bash
# Check www.earf.world serves the M7b tree (gate/tree16, main 41da022143) byte for byte, with noindex kept and the /brand/ cache rule on.
G=/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/gate
T=$G/tree16/spinoffs/barkhorn/site
B=https://www.earf.world
ok=0; bad=0
chk(){ if [ "$1" = "1" ]; then echo "ok   $2"; ok=$((ok+1)); else echo "BAD  $2"; bad=$((bad+1)); fi; }
same(){ local live want; live=$(curl -s --max-time 40 "$B$1" | sha256sum | cut -c1-16); want=$(sha256sum "$T/$2" | cut -c1-16); chk $([ "$live" = "$want" ] && echo 1 || echo 0) "$1 equals the tree's $2 ($live vs $want)"; }
# every page that changed since M6, plus two that did not
for p in tropos hemisphere core mantle; do for c in acid dust ember fog haze ice poison smoke; do same "/$p/$c" "$p/$c.html"; done; done
same "/" index.html; same "/contact" contact.html; same "/s/core-dust" s/core-dust.html
for f in img/rc/core-ember.webp img/rc/core-smoke-unlit.webp img/rc/hemisphere-ember-unlit.webp img/rc/tile-core-haze.webp img/rc/card-core-fog.jpg robots.txt brand/small/earf-globe-white-32.svg brand/icons/icon-ember-white.svg; do same "/$f" "$f"; done
for a in $(grep -o '/assets/site\.[a-z]*?v=[0-9a-f]*' $T/index.html | sort -u); do f=${a%%\?*}; same "$a" "${f#/}"; done
code=$(curl -s -o /tmp/earf404.html --max-time 30 -w '%{http_code}' "$B/no-such-page"); chk $([ "$code" = 404 ] && echo 1 || echo 0) "404 page answers 404 ($code)"
chk $([ "$(sha256sum </tmp/earf404.html | cut -c1-16)" = "$(sha256sum $T/404.html | cut -c1-16)" ] && echo 1 || echo 0) "404 body equals the tree's 404.html"
# the fix itself, on the live pages
n_exp=0; n_style=0; n_id=0
for p in tropos hemisphere core mantle; do for c in acid dust ember fog haze ice poison smoke; do h=$(curl -s --max-time 40 "$B/$p/$c"); echo "$h" | grep -q '<link rel="expect" href="#about-h" blocking="render">' && n_exp=$((n_exp+1)); echo "$h" | grep -q '<style>html' && n_style=$((n_style+1)); [ "$(echo "$h" | grep -o 'id="about-h"' | wc -l)" = 1 ] && n_id=$((n_id+1)); done; done
chk $([ $n_exp = 32 ] && echo 1 || echo 0) "expect line on $n_exp/32 live product pages"
chk $([ $n_style = 0 ] && echo 1 || echo 0) "no <style>html line on live product pages ($n_style found)"
chk $([ $n_id = 32 ] && echo 1 || echo 0) "exactly one id=about-h on $n_id/32 live product pages"
# noindex locks
for u in / /core/fog; do chk $(curl -s --max-time 30 "$B$u" | grep -c '<meta name="robots" content="noindex, nofollow">' | awk '{print ($1>0)?1:0}') "$u has the noindex meta"; done
for u in / /core/fog /brand/small/earf-globe-white-32.svg /img/rc/core-ember.webp; do xr=$(curl -s -o /dev/null -D - --max-time 30 "$B$u" | grep -i '^x-robots-tag' | tr -d '\r'); chk $(echo "$xr" | grep -qi 'noindex' && echo 1 || echo 0) "$u X-Robots-Tag: $xr"; done
chk $(curl -s --max-time 30 "$B/robots.txt" | grep -qx 'Disallow: /' && echo 1 || echo 0) "robots.txt still has Disallow: /"
# cache rules
cc(){ curl -s -o /dev/null -D - --max-time 30 "$B$1" | grep -i '^cache-control' | tr -d '\r'; }
c=$(cc /brand/small/earf-globe-white-32.svg); chk $(echo "$c" | grep -qi 'max-age=3600' && echo "$c" | grep -qi 'must-revalidate' && echo 1 || echo 0) "/brand/ $c"
c=$(cc /img/rc/core-ember.webp); chk $(echo "$c" | grep -qi 'max-age=3600' && echo 1 || echo 0) "/img/ $c"
c=$(cc "$(grep -o '/assets/site\.css?v=[0-9a-f]*' $T/index.html | head -1)"); chk $(echo "$c" | grep -qi 'immutable' && echo 1 || echo 0) "/assets/ $c"
for r in /colors/acid /tropos /lighting /core /mantle /hemisphere; do
  code=$(curl -s -o /dev/null --max-time 30 -w '%{http_code} %{redirect_url}' "$B$r"); chk $(echo "$code" | grep -qE '^30[1278]' && echo 1 || echo 0) "$r redirects ($code)"
done
echo "RESULT ok=$ok bad=$bad"
