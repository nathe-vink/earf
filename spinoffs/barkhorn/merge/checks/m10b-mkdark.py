# dark-frame variants of M10b as static copies: python3 mkdark.py <M10b site> <out> <D|AD>
import sys, os, subprocess, glob
src, out, V = sys.argv[1:4]
head = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'press-head.js')).read()
def R(s, a, b):
    assert s.count(a) == 1, a; return s.replace(a, b)
new = head
# D: no transition at reveal (a dropped fade, reduced motion) -> the data-near pictures decode async again
new = R(new, '(function(){var c=null,bf=0,', '(function(){var AS=0,c=null,bf=0,')
new = R(new, 'L[i].loading="eager";L[i].decoding="sync"', 'L[i].loading="eager";if(!AS)L[i].decoding="sync"')
new = R(new, 'if(!t)return;if(!ok){t.skipTransition();return}if(arr)hold(t);',
        'if(!t&&arr){AS=1;[].forEach.call(document.querySelectorAll("img[data-near]"),function(i){i.decoding="async"})}if(!t)return;if(!ok){t.skipTransition();return}if(arr)hold(t);')
css = ''
if V == 'AD':
    # A: on a chip arrival the blur is left off the first frame of a cut (--ground only), put on from the second
    new = R(new, 'mo.observe(D,{childList:true,subtree:true});', 'D.classList.add("ph-wait");mo.observe(D,{childList:true,subtree:true});')
    new = R(new, 'var ok=!tr&&same(f,P),arr=ok&&ty!=="reload"&&fresh(r,f);if(arr){keep(r.c);dbl()}',
            'var ok=!tr&&same(f,P),arr=ok&&ty!=="reload"&&fresh(r,f);if(arr){keep(r.c);dbl()}'
            'if(D.classList.contains("ph-wait")){var pw=function(){D.classList.remove("ph-wait");if(!D.className)D.removeAttribute("class")};if(t)pw();else requestAnimationFrame(function(){requestAnimationFrame(pw)})}')
    css = '<style>:root.ph-wait .fig.ph > img:first-child{background-image:none}</style>'
new = ''.join(new.split('\n')); old = ''.join(head.split('\n'))
assert not os.path.exists(out)
subprocess.check_call(['cp', '-al', src, out]); n = 0
for f in glob.glob(os.path.join(out, '*', '*.html')):
    s = open(f).read()
    if old not in s: continue
    s = s.replace(old, new)
    if css: s = s.replace('</head>', css + '</head>', 1)
    os.remove(f); open(f, 'w').write(s); n += 1
print(V, 'pages', n)
