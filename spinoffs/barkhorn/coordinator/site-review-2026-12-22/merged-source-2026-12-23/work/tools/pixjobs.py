# writes the pixel compare's jobs and pairs (work/checks/pix-jobs.json, pix-pairs.json)
import os, json, sys
M = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = os.path.dirname(os.path.dirname(M))
B = S + '/e78/b-chips/opt-3-swatches'
A = S + '/e78/a-logo'
SH = M + '/scratch/pix'
prods = sorted(f[:-5] for f in os.listdir(B) if f.endswith('.html') and f not in ('home.html', 'logo-sheet.html'))
assert len(prods) == 36, len(prods)
VP = [(1440, 900), (390, 844)]
jobs, pairs = [], []
def job(i, url, w, h): jobs.append(dict(id=i, url=url, w=w, h=h)); return SH + '/' + i
for w, h in VP:
    for pg in prods:
        mf = job(f'm-file-{pg}-{w}', f'file://{M}/{pg}.html', w, h)
        bf = job(f'b-file-{pg}-{w}', f'file://{B}/{pg}.html', w, h)
        mh = job(f'm-http-{pg}-{w}', f'http://127.0.0.1:8821/{pg}.html', w, h)
        pairs += [dict(label=f'{pg} {w} file:// merged vs b-chips opt-3', a=mf, b=bf),
                  dict(label=f'{pg} {w} http merged vs b-chips opt-3', a=mh, b=bf)]
    for pg, http in (('home', ''), ('logo-sheet', 'logo-sheet.html')):
        mf = job(f'm-file-{pg}-{w}', f'file://{M}/{pg}.html', w, h)
        af = job(f'a-file-{pg}-{w}', f'file://{A}/{pg}.html', w, h)
        mh = job(f'm-http-{pg}-{w}', f'http://127.0.0.1:8821/{http}', w, h)
        ah = job(f'a-http-{pg}-{w}', f'http://127.0.0.1:8822/{http}', w, h)
        pairs += [dict(label=f'{pg} {w} file:// merged vs a-logo', a=mf, b=af),
                  dict(label=f'{pg} {w} http merged vs a-logo http', a=mh, b=ah)]
json.dump(jobs, open(M + '/work/checks/pix-jobs.json', 'w'), indent=0)
json.dump(pairs, open(M + '/work/checks/pix-pairs.json', 'w'), indent=0)
print(len(jobs), 'shots,', len(pairs), 'pairs')
