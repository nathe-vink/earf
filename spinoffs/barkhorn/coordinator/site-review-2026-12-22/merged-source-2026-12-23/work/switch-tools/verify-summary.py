"""Sums up switch-verify.js's runs: every rule checked on every run, failures listed, and the numbers per viewport.
Usage: /usr/bin/python3 -I verify-summary.py <run json> [<run json> ...]"""
import sys, json
from collections import defaultdict

NAME = {'ember': 'Ember', 'dust': 'Dust', 'acid': 'Acid', 'poison': 'Poison', 'ice': 'Ice', 'haze': 'Haze', 'fog': 'Fog', 'smoke': 'Smoke'}
runs = [r for f in sys.argv[1:] for r in json.load(open(f))]
fails = []
per_vp = defaultdict(lambda: defaultdict(list))
fade_ms, delays = [], []
for r in runs:
    k = f"{r['page']} {r['vp']} {r['proto']}{' reduced-motion' if r['rm'] else ''}"
    def need(ok, what):
        if not ok: fails.append(f'{k}: {what}')
    st = r['start']
    need(st.get('button') is not False, 'no button')
    if st.get('button') is False: continue
    need(st['pressed'] == 'true' and st['shows'] == 'On' and not st['alt'] and st['twinOp'] == '0', f'start state {st}')
    t = r['twin']
    need(t and t['w'] == 1200 and t['h'] == 1500 and t['named'] == f"hemisphere-{r['tint']}-unlit.webp", f'twin {t}')
    need(t and t['src'] == ('img-add/rc/' if r['proto'] == 'file' else 'img/rc/') + f"hemisphere-{r['tint']}-unlit.webp", f'twin path {t and t["src"]}')
    need(t and t['alt'] == f"Hemisphere in {NAME[r['tint']]}, switched off.", f'twin alt {t and t["alt"]}')
    need(r['timing']['afterLoad'], f"twin asked for before load: {r['timing']}")
    delays += [s['t'] - r['timing']['loadAt'] for s in r['timing']['srcSet']]
    need(len(r['timing']['srcSet']) == 1, f"twin src set {len(r['timing']['srcSet'])} times")
    L = r['layout']
    need(L['inFigure'] and L['overPicture'], 'button not inside the picture')
    need(L['onFirstScreen'], f"button off the first screen {L['btn']}")
    need(not L['strangers'], f"something under the button: {L['strangers']}")
    need(L['sideways'] == 0, f"sideways scroll {L['sideways']}")
    need(all(v['area'] == 0 for v in L['others'].values()), f"overlap {L['others']}")
    need(L['gapLamp'] > 0 and L['gapCord'] > 0, f"button on the lamp: gap {L['gapLamp']} / cord {L['gapCord']}")
    v = per_vp[r['vp']]
    v['gapLamp'].append(L['gapLamp']); v['gapCord'].append(L['gapCord']); v['gapFn'].append(L['others']['fn']['gap']); v['gapHeader'].append(L['others']['header']['gap'])
    v['btn'].append(tuple(L['btn'])); v['w'].append(st['w'])
    need(r['css']['fade'] == ('none 0s ease' if r['rm'] else 'opacity 0.3s ease'), f"fade css {r['css']['fade']}")
    need(r['css']['knob'] == ('none 0s' if r['rm'] else 'transform, background-color 0.3s, 0.3s'), f"knob css {r['css']['knob']}")
    need(r['tabLands'], 'Tab from "Make first contact" does not land on the switch')
    need(r['ring'][0] == 'solid' and r['ring'][1] == '2px' and r['ring'][2], f"focus ring {r['ring']}")
    phone = int(r['vp'].split('x')[0]) < 600
    want = (['tap', 'tap', 'click', 'click'] if phone else ['click', 'click']) + ['Space', 'Enter']
    need([s['how'] for s in r['steps']] == want, f"steps {[s['how'] for s in r['steps']]}")
    for i, s in enumerate(r['steps']):
        exp = 'false' if i % 2 == 0 else 'true'
        off = exp == 'false'
        need(s['pressed'] == exp, f"{s['how']} #{i}: aria-pressed {s['pressed']}, wanted {exp}")
        need(s['alt'] == off and s['twinOp'] == ('1' if off else '0') and s['firstOp'] == '1', f"{s['how']} #{i}: picture state {s}")
        need(s['firstHidden'] == ('true' if off else 'false') and s['twinHidden'] == ('false' if off else 'true'), f"{s['how']} #{i}: aria-hidden {s['firstHidden']}/{s['twinHidden']}")
        need(s['shows'] == ('Off' if off else 'On'), f"{s['how']} #{i}: label {s['shows']}")
        need(s['h'] == 44 and s['w'] == st['w'], f"{s['how']} #{i}: button {s['w']}x{s['h']} (start {st['w']}x{st['h']})")
        if r['rm']:
            need(s['events'] == 0, f"{s['how']} #{i}: {s['events']} transition events under reduced motion")
        else:
            need(s['fadeElapsed'] == 0.3, f"{s['how']} #{i}: fade elapsed {s['fadeElapsed']}")
            need(sorted(s['knob']) == ['background-color 0.3', 'transform 0.3'], f"{s['how']} #{i}: knob {s['knob']}")
            if s['fadeMs'] is not None: fade_ms.append(s['fadeMs'])
    need(st['h'] == 44, f"button height {st['h']}")
    need(all(x['status'] == 200 and x['type'] == 'image/webp' for x in r['reqs']) and len(r['reqs']) == 1, f"twin responses {r['reqs']}")
    need(not r['errs'], f"errors {r['errs']}")
n_rm = sum(1 for r in runs if r['rm'])
print(f"{len(runs)} runs ({len(runs) - n_rm} normal, {n_rm} under reduced motion), {sum(len(r.get('steps', [])) for r in runs)} presses; failures: {len(fails)}")
for f in fails[:40]: print('  FAIL', f)
print(f"fade, transition start to end (wall clock, frame-rounded): {min(fade_ms)}-{max(fade_ms)} ms over {len(fade_ms)} presses; the browser's elapsedTime: 0.3 s on every one")
print(f"unlit picture asked for {min(delays):.1f}-{max(delays):.1f} ms after the load event")
for vp, v in per_vp.items():
    print(f"  {vp:>8}: button {sorted(set(v['w']))} px wide x 44, at {sorted(set(v['btn']))}; gap to lamp {min(v['gapLamp'])}-{max(v['gapLamp'])}, cord {min(v['gapCord'])}-{max(v['gapCord'])}, "
          f"footnote {min(v['gapFn'])}-{max(v['gapFn'])}, header {min(v['gapHeader'])}-{max(v['gapHeader'])} px")
