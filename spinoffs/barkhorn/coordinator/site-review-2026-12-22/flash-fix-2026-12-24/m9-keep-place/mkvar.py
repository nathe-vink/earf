# usage: python3 -I mkvar.py SRC_SITE OUT_SITE variant   (variant: kpe = keep-place + ::view-transition pointer-events:none + no re-dispatch;
#        kp = keep-place, no re-dispatch, no pointer-events rule)
import sys, os, subprocess, glob
src, out, var = sys.argv[1], sys.argv[2], sys.argv[3]
if os.path.exists(out): sys.exit("exists: " + out)
os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.check_call(['cp', '-al', src, out])
MOVE = 'if(scrollY>0){mv=1;D.style.overflowAnchor=document.body.style.overflowAnchor="none";document.body.style.transform="translateY("+scrollY+"px)";try{t.finished.then(function(){if(document.visibilityState==="visible")back()},nop)}catch(x){}}'
SAVE = 'try{var q=document.querySelector("nav.chips");sessionStorage.setItem("earf-kp",JSON.stringify({h:to,t:Date.now(),y:scrollY,c:q?q.getBoundingClientRect().top:null}))}catch(x){}'
GATE = 'if(tr||!same(f,P)){t.skipTransition();return}'
PLACE = 'try{var s=JSON.parse(sessionStorage.getItem("earf-kp")||"null");sessionStorage.removeItem("earf-kp");if(s&&s.h===P&&Date.now()-s.t<1e4){var q=document.querySelector("nav.chips"),y=s.y;if(q&&s.c!=null)y=q.getBoundingClientRect().top+scrollY-s.c;if(y>0)scrollTo(0,y)}}catch(x){}'
ON = 'function on(g){if(g.target!==D)return;try{t.skipTransition()}catch(x){}var l=document.elementFromPoint(g.clientX,g.clientY),a=l&&l.closest?l.closest("a[href],button"):null;if(a&&a!==D){g.stopPropagation();g.preventDefault();a.click()}}function off(){removeEventListener("click",on,true)}addEventListener("click",on,true);try{t.finished.then(off,off)}catch(x){off()}'
STY = '<style>@view-transition{navigation:auto}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}</style>'
STY2 = '<style>@view-transition{navigation:auto}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}::view-transition{pointer-events:none}</style>'
n = 0
for p in sorted(glob.glob(os.path.join(out, '*', '*.html'))):
    s = open(p, encoding='utf-8').read()
    if MOVE not in s: continue
    assert s.count(MOVE) == 1 and s.count(GATE) == 1 and s.count(ON) == 1 and s.count(STY) == 1, p
    s = s.replace(MOVE, SAVE).replace(GATE, GATE + PLACE).replace(ON, '')
    if var == 'kpe': s = s.replace(STY, STY2)
    tmp = p + '.tmp'
    open(tmp, 'w', encoding='utf-8').write(s)
    os.replace(tmp, p)   # new inode: the hard-linked source file is untouched
    n += 1
print(var, 'pages rewritten:', n)
