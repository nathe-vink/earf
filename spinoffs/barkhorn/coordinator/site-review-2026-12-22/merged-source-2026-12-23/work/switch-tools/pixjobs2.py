# The switch stage's pixel compare at rest: the merged build after the switch (e80/merge; http on 8823) against the
# merge stage's own output (its snapshot e80/sw/base; http on 8824). The nine Hemisphere pages at six viewports, every
# other page at 1440x900 and 390x844; both copies (file:// and http). Writes the jobs and pairs into work/switch/checks/.
import os, json
M = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
E = os.path.dirname(M)
B = E + '/sw/base'
SH = E + '/sw/pix'
pages = sorted(f[:-5] for f in os.listdir(M) if f.endswith('.html'))
assert len(pages) == 38 and sorted(f[:-5] for f in os.listdir(B) if f.endswith('.html')) == pages
hemi = [p for p in pages if p.startswith('hemisphere')]
VP6 = [(1440, 900), (1280, 800), (1280, 720), (1440, 560), (390, 844), (320, 640)]
VP2 = [(1440, 900), (390, 844)]
jobs, pairs = [], []
def job(i, url, w, h): jobs.append(dict(id=i, url=url, w=w, h=h)); return SH + '/' + i
for pg in pages:
    for w, h in (VP6 if pg in hemi else VP2):
        http = 'index.html' if pg == 'home' else pg + '.html'
        af = job(f'after-file-{pg}-{w}x{h}', f'file://{M}/{pg}.html', w, h)
        bf = job(f'before-file-{pg}-{w}x{h}', f'file://{B}/{pg}.html', w, h)
        ah = job(f'after-http-{pg}-{w}x{h}', f'http://127.0.0.1:8823/{http}', w, h)
        bh = job(f'before-http-{pg}-{w}x{h}', f'http://127.0.0.1:8824/{http}', w, h)
        pairs += [dict(label=f'{pg} {w}x{h} file://', a=af, b=bf), dict(label=f'{pg} {w}x{h} http', a=ah, b=bh)]
json.dump(jobs, open(M + '/work/switch/checks/pix-jobs.json', 'w'), indent=0)
json.dump(pairs, open(M + '/work/switch/checks/pix-pairs.json', 'w'), indent=0)
print(len(jobs), 'shots,', len(pairs), 'pairs')
