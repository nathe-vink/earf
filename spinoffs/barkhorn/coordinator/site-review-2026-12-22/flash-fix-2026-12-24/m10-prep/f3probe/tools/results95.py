# f3probe: one results.json from the summaries (frames per mode, timing, hold-click, first-visit requests, errors)
import json, glob, os, collections
E = '/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/f3probe'
R = {'frames': {}, 'timing': None, 'holdclick': [], 'reqs': None, 'errors': {}}
for m in ('A', 'B', 'C'):
    p = os.path.join(E, 'logs', f'sum_{m}.json')
    if os.path.exists(p): R['frames'][m] = json.load(open(p))
p = os.path.join(E, 'logs', 'sum_D.json')
if os.path.exists(p): R['timing'] = json.load(open(p))
for f in sorted(glob.glob(os.path.join(E, 'runs/E*/*/meta.json'))):
    M = json.load(open(f)); lg = M['log']
    first_to = '/%s/%s' % (M['C']['piece'], M['C']['to'])
    rv = next((e for e in lg if e['ev'] == 'pagereveal' and e['p'] == first_to), {})
    T = lambda e: round(e['t'] - rv.get('t', M['tPress']), 1)
    ev = [(T(e), e['p'], e['ev'], {k: v for k, v in e.items() if k in ('tg', 'hold', 'avt', 'vt', 'trusted')}) for e in lg if e['ev'] in ('pagereveal', 'holdOn', 'holdOff', 'pointerdown', 'pointerup', 'pointercancel', 'mouseup', 'click', 'SKIP', 'ready', 'finished', 'finishedRej', 'readyRej', 'pageswap')]
    pd = next((e for e in lg if e['ev'] == 'pointerdown' and e['p'] == first_to and e['t'] > rv.get('t', 0)), None)
    R['holdclick'].append({'run': os.path.basename(os.path.dirname(os.path.dirname(f))) + '/' + M['TAG'], 'fetch_held': bool(M['held']), 'press_in_hold': bool(pd and pd.get('hold')), 'press_in_transition': bool(pd and pd.get('avt')),
                           'skipped': any(e['ev'] == 'SKIP' and pd and e['t'] >= pd['t'] for e in lg), 'release_arrived': any(e['ev'] == 'pointerup' and pd and e['t'] >= pd['t'] and e['p'] == first_to for e in lg),
                           'went_through': M['rest']['u'] != first_to, 'click': M['CLICK'], 'delay_after_commit': M['DELAY'], 'held': M['held'], 'final': M['rest']['u'], 'final_sy': M['rest']['sy'], 'light': M['rest']['light'], 'events_ms_from_first_reveal': ev, 'errs': M['errs']})
p = os.path.join(E, 'logs', 'reqs.json')
if os.path.exists(p):
    Q = json.load(open(p)); cmp = collections.defaultdict(lambda: {'pages': 0, 'same_requests': 0, 'diff': [], 'same_img_attrs': 0, 'errs': 0, 'html_class_or_style': 0})
    for k, v in Q.items():
        name, dn, page = k.split('|')
        if name == 'V0': continue
        b = Q.get(f'V0|{dn}|{page}')
        c = cmp[name]; c['pages'] += 1; c['errs'] += len(v['errs'])
        if b and b['reqs'] == v['reqs']: c['same_requests'] += 1
        else: c['diff'].append([dn, page, sorted(set(v['reqs']) ^ set(b['reqs'] if b else []))[:6]])
        if b and b['imgs'] == v['imgs']: c['same_img_attrs'] += 1
        if v['cls'] or v['hs']: c['html_class_or_style'] += 1
    R['reqs'] = {'v0_pages': sum(1 for k in Q if k.startswith('V0|')), 'v0_errs': sum(len(v['errs']) for k, v in Q.items() if k.startswith('V0|')), 'v0_requests_per_page': sorted({len(v['reqs']) for k, v in Q.items() if k.startswith('V0|')}), 'variants': dict(cmp)}
errs = collections.Counter(); runs = collections.Counter()
for f in glob.glob(os.path.join(E, 'runs/*/*/meta.json')):
    if '-gap' in f: continue
    M = json.load(open(f)); key = M['TAG'].split('-')[0] + ' ' + M['MODE']
    runs[key] += 1; errs[key] += len(M['errs']) + sum(1 for e in M['log'] if e['ev'] in ('rej', 'error'))
R['errors'] = {k: {'runs': runs[k], 'errors': errs[k]} for k in sorted(runs)}
json.dump(R, open(os.path.join(E, 'results.json'), 'w'), indent=1)
print('holdclick:'); [print('  ', h['run'], 'fetch_held', h['fetch_held'], 'press_in_hold', h['press_in_hold'], 'in_transition', h['press_in_transition'], 'skipped', h['skipped'], 'release_arrived', h['release_arrived'], 'went_through', h['went_through'], '->', h['final']) for h in R['holdclick']]
print(json.dumps({'errors': R['errors'], 'reqs': R['reqs'] and {k: {kk: vv for kk, vv in v.items() if kk != 'diff'} for k, v in R['reqs']['variants'].items()}, 'holdclick': [(h['run'], h['final'], [e[2] + ('(hold=%s,tg=%s)' % (e[3].get('hold'), e[3].get('tg')) if e[2] == 'pointerdown' else '') + '@' + str(e[0]) for e in h['events_ms_from_first_reveal']]) for h in R['holdclick']]}, indent=1)[:6000])
