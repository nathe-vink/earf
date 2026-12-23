# The light switch's checks, end to end, in throwaway copies of this build (scratch/switch-test/<case>/), never in the
# build itself: SWITCH stays empty in src/build.py. Each case copies src/, sets SWITCH to its pairs, puts its pictures in
# its own img-add/rc/, runs the build and records whether it passed and what it printed.
# /usr/bin/python3 -I work/tools/switch_test.py
import os, sys, json, shutil, subprocess, re
import numpy as np
from PIL import Image

M = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = os.path.dirname(os.path.dirname(M))                       # the scratchpad
RC = S + '/gate/tree8/spinoffs/barkhorn/site/img/rc/'
CAL = os.path.join(M, 'scratch', 'calib-check')              # the post step's WebPs of the unlit masters (made here)
T = os.path.join(M, 'scratch', 'switch-test')
SYN = os.path.join(T, 'synthetic')                           # made-up twins that must fail, made here
os.makedirs(SYN, exist_ok=True)


def lin(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def enc(l):
    v = np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.clip(l, 0, None), 1 / 2.4) - 0.055)
    return np.clip(np.round(v * 255), 0, 255).astype(np.uint8)


# synthetic 1: the Ember unlit twin with one 64 x 64 px patch of wall made brighter (about +20 L*), in the middle of the
# frame, clear of the corners: the shift and paper checks pass, the 8 x 8 tile check must stop it
u = np.asarray(Image.open(os.path.join(CAL, 'ember-unlit.webp')).convert('RGB')).astype(float)
l = lin(u)
y0, x0 = 700, 120
l[y0:y0 + 64, x0:x0 + 64] *= 3.0
Image.fromarray(enc(l)).save(os.path.join(SYN, 'hemisphere-ember-patch.webp'), 'WEBP', lossless=True)
# synthetic 2: the lit picture itself with its lower left corner square (1/8 of the height and width) lifted by about
# 0.8 L*: no tile rises 1 L*, so only the corner check can stop it
a = np.asarray(Image.open(RC + 'hemisphere-ember.webp').convert('RGB')).astype(float)
h, w = a.shape[:2]
l = lin(a)
k = (1 + 0.8 / (12.7 + 16)) ** 3          # L* (about 12.7 there) up by 0.8: Y times k
l[h - h // 8:, :w // 8] *= k
Image.fromarray(enc(l)).save(os.path.join(SYN, 'hemisphere-ember-corner.webp'), 'WEBP', lossless=True)

PAIR = lambda tint, twin, name: (f'hemisphere-{tint}.webp', dict(shown='on', twin=twin, label='Light', phone='top',
                                                                  twin_alt=f'Hemisphere in {name}, switched off.'))
CASES = [
    ('real-three', 'pass', {f'hemisphere-{t}-unlit.webp': os.path.join(CAL, f'{t}-unlit.webp') for t in ('ember', 'ice', 'poison')},
     [PAIR('ember', 'hemisphere-ember-unlit.webp', 'Ember'), PAIR('ice', 'hemisphere-ice-unlit.webp', 'Ice'),
      PAIR('poison', 'hemisphere-poison-unlit.webp', 'Poison')]),
    ('off-rig', 'fail', {}, [PAIR('ember', 'hemisphere-ember-off.webp', 'Ember')]),
    ('patch', 'fail', {'hemisphere-ember-patch.webp': os.path.join(SYN, 'hemisphere-ember-patch.webp')},
     [PAIR('ember', 'hemisphere-ember-patch.webp', 'Ember')]),
    ('corner', 'fail', {'hemisphere-ember-corner.webp': os.path.join(SYN, 'hemisphere-ember-corner.webp')},
     [PAIR('ember', 'hemisphere-ember-corner.webp', 'Ember')]),
    ('name-clash', 'fail', {'hemisphere-ember.webp': os.path.join(CAL, 'ember-unlit.webp')}, []),
]


def setup(name, files, pairs):
    d = os.path.join(T, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'img-add', 'rc'))
    os.makedirs(os.path.join(d, 'work'))
    shutil.copytree(os.path.join(M, 'src'), os.path.join(d, 'src'), ignore=shutil.ignore_patterns('__pycache__'))
    for x in ('brand', 'fonts'):
        os.symlink(os.path.join(M, x), os.path.join(d, x))
    shutil.copyfile(os.path.join(M, 'work', 'alts.json'), os.path.join(d, 'work', 'alts.json'))
    for f, src in files.items():
        shutil.copyfile(src, os.path.join(d, 'img-add', 'rc', f))
    p = os.path.join(d, 'src', 'build.py')
    s = open(p, encoding='utf-8').read()
    line = 'SWITCH = {}       # a real twin goes here, as in NEAR, once rendered; the checks below then decide\n'
    assert s.count(line) == 1
    s = s.replace(line, 'SWITCH = ' + repr(dict(pairs)) + '   # TEST CASE ' + name + '\n')
    open(p, 'w', encoding='utf-8').write(s)
    return d


def run(d):
    r = subprocess.run(['/usr/bin/python3', '-I', os.path.join(d, 'src', 'build.py')], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, [x for x in out if x.startswith(('switch ', 'PREVIEW', 'AssertionError', 'built', 'Traceback')) or 'Error' in x]


report = {}
for name, want, files, pairs in CASES:
    d = setup(name, files, pairs)
    code, lines = run(d)
    got = 'pass' if code == 0 else 'fail'
    report[name] = dict(expected=want, got=got, lines=lines)
    print(f'== {name}: expected {want}, got {got}')
    for x in lines:
        print('   ', x[:400])

# the passing case, looked at: which pages carry a switch, where their twins point, and site/img/rc's copies
d = os.path.join(T, 'real-three')
pages = sorted(f for f in os.listdir(d) if f.endswith('.html') and 'class="light"' in open(os.path.join(d, f), encoding='utf-8').read())
spages = sorted(f for f in os.listdir(os.path.join(d, 'site')) if f.endswith('.html') and 'class="light"' in open(os.path.join(d, 'site', f), encoding='utf-8').read())
twins = sorted(set(re.findall(r'data-twin="([^"]+)"', ''.join(open(os.path.join(d, f), encoding='utf-8').read() for f in pages))))
stwins = sorted(set(re.findall(r'data-twin="([^"]+)"', ''.join(open(os.path.join(d, 'site', f), encoding='utf-8').read() for f in spages))))
copies = {}
for f in os.listdir(os.path.join(d, 'img-add', 'rc')):
    p = os.path.join(d, 'site', 'img', 'rc', f)
    copies[f] = dict(real_file=os.path.isfile(p) and not os.path.islink(p),
                     same_bytes=open(p, 'rb').read() == open(os.path.join(d, 'img-add', 'rc', f), 'rb').read())
print('pages with a switch (file://):', pages)
print('pages with a switch (site/):', spages)
print('twins (file://):', twins)
print('twins (site/):', stwins)
print('site/img/rc copies:', copies)
# a picture taken out of img-add/rc/ leaves site/img/rc/ too, and a stray file there goes
os.remove(os.path.join(d, 'img-add', 'rc', 'hemisphere-poison-unlit.webp'))
open(os.path.join(d, 'site', 'img', 'rc', 'stray.webp'), 'wb').write(b'x')
src = os.path.join(d, 'src', 'build.py')
s = open(src, encoding='utf-8').read()
s2 = re.sub(r", 'hemisphere-poison\.webp': \{[^}]*\}", '', s)
assert s2 != s
open(src, 'w', encoding='utf-8').write(s2)
code, lines = run(d)
left = sorted(os.listdir(os.path.join(d, 'site', 'img', 'rc')))
print('after taking Poison out: build', 'passed' if code == 0 else 'failed', '| poison twin left in site/img/rc:',
      'hemisphere-poison-unlit.webp' in left, '| stray file left:', 'stray.webp' in left, '| files in site/img/rc:', len(left))
report['_looked_at'] = dict(pages=pages, site_pages=spages, twins=twins, site_twins=stwins, copies=copies,
                            after_removal=dict(code=code, poison_left='hemisphere-poison-unlit.webp' in left, stray_left='stray.webp' in left, n=len(left)))
# a site/img left as a link (as a-logo's site/ had it, into gate/): the build takes the link away and never follows it.
# Here the link points at a stand-in folder in scratch/ holding one file, which must come through untouched
dummy = os.path.join(T, 'stand-in-img')
os.makedirs(os.path.join(dummy, 'rc'), exist_ok=True)
open(os.path.join(dummy, 'rc', 'keep-me.webp'), 'wb').write(b'stand-in')
shutil.rmtree(os.path.join(d, 'site', 'img'))
os.symlink(dummy, os.path.join(d, 'site', 'img'))
code, lines = run(d)
kept = sorted(os.listdir(os.path.join(dummy, 'rc')))
img = os.path.join(d, 'site', 'img')
print('site/img left as a link: build', 'passed' if code == 0 else 'failed', '| site/img now a real folder:', os.path.isdir(img) and not os.path.islink(img),
      '| stand-in folder untouched:', kept == ['keep-me.webp'] and open(os.path.join(dummy, 'rc', 'keep-me.webp'), 'rb').read() == b'stand-in')
report['_link_guard'] = dict(code=code, real_dir=os.path.isdir(img) and not os.path.islink(img), stand_in=kept)
json.dump(report, open(os.path.join(M, 'work', 'checks', 'switch-test.json'), 'w'), indent=1)
