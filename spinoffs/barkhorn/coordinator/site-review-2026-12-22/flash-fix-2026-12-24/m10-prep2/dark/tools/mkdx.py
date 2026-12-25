# e96/dark diagnostic tree DX: a copy of a site tree (cp -al) in which only two pages are rewritten (new file + os.replace,
# so the hard-linked source files are never written):
#   core/ice.html (the old page of the d-core switch) gets <style>html{background:#ff00ff}</style>   (magenta root background)
#   core/fog.html (the new page)                       gets <style>html{background:#00ffff}</style>   (cyan root background)
# The body keeps its own background #121114 and still covers the whole page, so both pages look the same at rest; only the
# root (canvas) colour changes. A dark frame then shows which background it is: magenta = the old page's root background,
# cyan = the new page's root background, #121114 = the body's own box painted without its content.
# usage: python3 -I mkdx.py SRC_SITE OUT_SITE
import sys, os, subprocess
src, out = sys.argv[1], sys.argv[2]
if os.path.exists(out): sys.exit('exists: ' + out)
os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.check_call(['cp', '-al', src, out])
ANCHOR = '<meta charset="utf-8">'
for rel, col in (('core/ice.html', '#ff00ff'), ('core/fog.html', '#00ffff')):
    p = os.path.join(out, rel); s = open(p, encoding='utf-8').read()
    assert s.count(ANCHOR) == 1, p
    s = s.replace(ANCHOR, ANCHOR + '\n<style>html{background:%s}</style>' % col)
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: f.write(s)
    os.replace(tmp, p)
    print('rewrote', rel, col)
