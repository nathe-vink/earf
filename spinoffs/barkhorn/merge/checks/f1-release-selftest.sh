#!/bin/bash
# (F1b) f1-release.py must fail every bad case and pass a good one; all on temp copies, never committed.
# Usage: bash merge/checks/f1-release-selftest.sh <built site> <gen.py>
SITE=$1; GEN=$2; CK=$(dirname "$0")/f1-release.py; T=$(mktemp -d); bad=0
KEY=00000000-0000-4000-8000-000000000000
mk() { rm -rf $T/s $T/gen.py; cp -a "$SITE" $T/s; cp "$GEN" $T/gen.py; }
good() { sed -i "s/^FORM_KEY = '[^']*'/FORM_KEY = '$KEY'/; s/^PRIVACY_DATE = '[^']*'/PRIVACY_DATE = 'December 29, 2026'/" $T/gen.py; grep -rl 'name="access_key" value=""' $T/s | xargs sed -i "s/name=\"access_key\" value=\"\"/name=\"access_key\" value=\"$KEY\"/"; sed -i 's/Effective \[EFFECTIVE DATE\]/Effective December 29, 2026/' $T/s/privacy.html; }
run() { python3 "$CK" $T/s $T/gen.py > $T/out 2>&1; echo $?; }
t() { local want=$1 name=$2 got; got=$(run); if [ "$got" = "$want" ]; then echo "ok   $name (exit $got)"; else echo "FAIL $name (exit $got, want $want)"; sed 's/^/     /' $T/out | head -4; bad=1; fi; }
mk; t 1 "as built: empty key, date placeholder"
mk; good; t 0 "a UUID key in gen.py and every form, a real date"
mk; good; sed -i "s/^FORM_KEY = '[^']*'/FORM_KEY = ''/" $T/gen.py; grep -rl "value=\"$KEY\"" $T/s | xargs sed -i "s/value=\"$KEY\"/value=\"\"/"; t 1 "an empty key"
mk; good; sed -i "s/^FORM_KEY = '[^']*'/FORM_KEY = 'YOUR_ACCESS_KEY_HERE'/" $T/gen.py; grep -rl "value=\"$KEY\"" $T/s | xargs sed -i "s/value=\"$KEY\"/value=\"YOUR_ACCESS_KEY_HERE\"/"; t 1 "YOUR_ACCESS_KEY_HERE"
mk; good; sed -i 's/Effective December 29, 2026/Effective TBD/' $T/s/privacy.html; t 1 "the date TBD"
mk; good; rm $T/s/privacy.html; t 1 "privacy.html missing"
mk; good; sed -i "s/^FORM_KEY = '[^']*'/FORM_KEY = '11111111-1111-4111-8111-111111111111'/" $T/gen.py; t 1 "a stale build (built key differs from gen.py)"
mk; good; sed -i "s/value=\"$KEY\"/value=\"\"/" $T/s/core/ember.html; t 1 "one page with an empty key"
mk; good; sed -i "s/^RETENTION = RETENTIONS\[0\]/RETENTION = 'forever'/" $T/gen.py; t 1 "RETENTION not one of the two"
mk; good; sed -i 's|</main>|<form method="post" action="https://api.web3forms.com/submit"><input name="x"></form></main>|' $T/s/sent.html; t 1 "another form posting to Web3Forms"
mk; good; sed -i 's|<form class="mailform"[^>]*data-form>|<form class="mailform">|' $T/s/index.html; t 1 "33 data-form forms"
mk; good; sed -i "s/^PRIVACY_DATE = '[^']*'/PRIVACY_DATE = '[EFFECTIVE DATE]'/" $T/gen.py; t 1 "privacy.html dated by hand, the placeholder still in gen.py"
mk; good; sed -i "s/^RETENTION = RETENTIONS\[0\]/RETENTION = RETENTIONS[1]/" $T/gen.py; t 1 "RETENTION changed without a rebuild"
mk; good; sed -i 's|action="https://api.web3forms.com/submit"|action="https://example.org/submit"|' $T/s/core/ember.html; t 1 "a form posting elsewhere"
mk; good; sed -i 's|<input type="hidden" name="redirect" value="https://www.earf.world/sent">||' $T/s/core/ember.html; t 1 "a missing redirect"
mk; good; sed -i 's|value="https://www.earf.world/sent"|value="https://earf.world/sent"|' $T/s/core/ember.html; t 1 "the apex redirect"
mk; good; sed -i "s/^PRIVACY_DATE = '[^']*'/PRIVACY_DATE = 'February 31, 2027'/" $T/gen.py; sed -i 's/Effective December 29, 2026/Effective February 31, 2027/' $T/s/privacy.html; t 1 "February 31, 2027"
mk; good; sed -i "s/^RETENTION = RETENTIONS\[0\]/RETENTION = RETENTIONS[1]/" $T/gen.py; sed -i 's/keeps a copy for up to three years\./keeps a copy for 30 days./' $T/s/privacy.html; t 0 "30 days, rebuilt (control)"
mk; good; sed -i 's|<form class="mailform" method="post"|<form class="mailform" method="get"|' $T/s/core/ember.html; t 1 "a form with method get"
rm -rf $T; [ $bad = 0 ] && echo "selftest PASS" || { echo "selftest FAIL"; exit 1; }
