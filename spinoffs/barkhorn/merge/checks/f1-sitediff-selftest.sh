#!/bin/bash
# (F1c) f1-sitediff.py must fail when an old CSS rule or an old JS line is changed; temp copies only.
# Usage: bash merge/checks/f1-sitediff-selftest.sh OLD NEW
OLD=$1; NEW=$2; CK=$(dirname "$0")/f1-sitediff.py; T=$(mktemp -d); bad=0
t() { local want=$1 name=$2; python3 "$CK" "$OLD" $T/s > $T/out 2>&1; got=$?; if [ $got = $want ]; then echo "ok   $name (exit $got)"; else echo "FAIL $name (exit $got, want $want)"; bad=1; fi; grep "assets" $T/out | head -2 | sed 's/^/     /'; }
rm -rf $T/s; cp -a "$NEW" $T/s; t 0 "as built"
rm -rf $T/s; cp -a "$NEW" $T/s; sed -i '0,/^\.btn { display: inline-flex;/s//.btn { display: flex;/' $T/s/assets/site.css; t 1 "an old CSS rule changed (.btn display)"
rm -rf $T/s; cp -a "$NEW" $T/s; sed -i "0,/const KEYS = \['ArrowUp'/s//const KEYS = ['ArrowLeft'/" $T/s/assets/site.js; t 1 "an old JS line changed (the opening's KEYS)"
rm -rf $T; [ $bad = 0 ] && echo "sitediff selftest PASS" || { echo "sitediff selftest FAIL"; exit 1; }
