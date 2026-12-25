# f3probe: picture-fix variants of M9, built with cp -al; only the 32 product pages are rewritten, each through a new
# file + os.replace (new inode), so the hard-linked M9 source files are never written.
# usage: python3 -I mkvar95.py SRC_SITE OUT_SITE V0|V1|V1A|V2|V3|V3A|V2S
#   V0  = M9 as is
#   V1  = fade hold, CSS: :root.vt-wait::view-transition-new(root){animation-play-state:paused}, class set in pagereveal
#   V1A = fade hold, Web Animations: pause() the ::view-transition-new(root) animations at t.ready, play() on release
#   V2  = eager + sync: head-script MutationObserver on a keep arrival, disconnected at DOMContentLoaded
#   V3  = V1 + V2, V3A = V1A + V2
#   V2S = extra: like V2 but only decoding=sync (loading=lazy kept), to see whether the eager part is needed
import sys, os, subprocess, glob
src, out, var = sys.argv[1], sys.argv[2], sys.argv[3]
if os.path.exists(out): sys.exit("exists: " + out)
os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.check_call(['cp', '-al', src, out])

STY = '<style>@view-transition{navigation:auto}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}</style>'
STY1 = '<style>@view-transition{navigation:auto}@media (prefers-reduced-motion:reduce){@view-transition{navigation:none}}:root.vt-wait::view-transition-new(root){animation-play-state:paused}</style>'
KEEP = 'if(ok&&ty!=="reload"&&r&&r.p===P&&r.f===f&&Math.abs(Date.now()-r.t)<1e4)keep(r.c);if(!t)return;if(!ok){t.skipTransition();return}'
KEEP1 = 'var kp=ok&&ty!=="reload"&&r&&r.p===P&&r.f===f&&Math.abs(Date.now()-r.t)<1e4;if(kp)keep(r.c);if(!t)return;if(!ok){t.skipTransition();return}if(kp)hold(t);'
REV = 'addEventListener("pagereveal",function(e){'
CLICK = 'document.addEventListener("click",function(e){'
# pictures intersecting the viewport (at the kept place: keep() has already scrolled), decoded or 150 ms, whichever first
INVIEW = 'function seen(){return[].filter.call(document.images,function(i){var b=i.getBoundingClientRect();return b.width>0&&b.height>0&&b.bottom>0&&b.top<innerHeight&&b.right>0&&b.left<innerWidth})}function ready(){return Promise.race([Promise.all(seen().map(function(i){return i.decode().then(nop,nop)})),new Promise(function(z){setTimeout(z,150)})])}'
# V1: CSS pause of the new layer (old page stays shown) until ready(); class removed on release or when the transition ends
HOLD_CSS = INVIEW + 'function hold(t){var w=1;function go(){if(!w)return;w=0;D.classList.remove("vt-wait")}D.classList.add("vt-wait");ready().then(go);try{t.finished.then(go,go)}catch(x){go()}}'
# V1A: Web Animations pause at t.ready, play on release; never touched again once the transition has ended or been skipped
HOLD_WA = INVIEW + 'function hold(t){var w=1,A=[];function go(){if(!w)return;w=0;A.forEach(function(a){try{a.play()}catch(x){}});A=[]}function end(){w=0;A=[]}t.ready.then(function(){if(!w)return;A=document.getAnimations().filter(function(a){return a.effect&&a.effect.pseudoElement==="::view-transition-new(root)"});A.forEach(function(a){a.pause()})},nop);ready().then(go);try{t.finished.then(end,end)}catch(x){end()}}'
# V2: decided before the body is parsed; same tests as the keep in pagereveal (record for this path, from another colour
# of the same piece, under 10 s old, not a traverse or reload)
EAGER = '(function(){var r=null,f="",ty="";try{r=JSON.parse(ss().getItem(K))}catch(x){}if(!r)return;try{var N=navigation.activation;ty=N.navigationType;f=new URL(N.from.url).pathname}catch(x){try{f=new URL(document.referrer).pathname}catch(y){}}try{var T=(performance.getEntriesByType("navigation")[0]||{}).type;if(T==="back_forward")ty="traverse";if(T==="reload")ty="reload"}catch(z){}if(ty==="traverse"||ty==="reload"||r.p!==P||r.f!==f||!same(f,P)||!(Math.abs(Date.now()-r.t)<1e4))return;function fx(n){if(n.nodeType!==1)return;if(n.tagName==="IMG"){if(n.getAttribute("loading")==="lazy"){n.setAttribute("loading","eager");n.setAttribute("decoding","sync")}return}if(n.firstElementChild){var l=n.querySelectorAll("img[loading=lazy]");for(var i=0;i<l.length;i++)fx(l[i])}}function run(m){for(var i=0;i<m.length;i++){var a=m[i].addedNodes;for(var j=0;j<a.length;j++)fx(a[j])}}var o=new MutationObserver(run);o.observe(D,{childList:true,subtree:true});document.addEventListener("DOMContentLoaded",function(){run(o.takeRecords());o.disconnect()})})();'

EAGER_S = EAGER.replace('if(n.getAttribute("loading")==="lazy"){n.setAttribute("loading","eager");n.setAttribute("decoding","sync")}', 'if(n.getAttribute("loading")==="lazy")n.setAttribute("decoding","sync");')
assert EAGER_S != EAGER
hold = {'V1': HOLD_CSS, 'V3': HOLD_CSS, 'V1A': HOLD_WA, 'V3A': HOLD_WA}.get(var)
eager = var in ('V2', 'V3', 'V3A', 'V2S')
n = 0
for p in sorted(glob.glob(os.path.join(out, '*', '*.html'))):
    s = open(p, encoding='utf-8').read()
    if KEEP not in s: continue
    assert s.count(KEEP) == 1 and s.count(STY) == 1 and s.count(REV) == 1 and s.count(CLICK) == 1, p
    if var == 'V0': continue
    if hold:
        s = s.replace(STY, STY1) if var in ('V1', 'V3') else s
        s = s.replace(KEEP, KEEP1).replace(REV, hold + REV)
    if eager: s = s.replace(CLICK, (EAGER_S if var == 'V2S' else EAGER) + CLICK)
    tmp = p + '.tmp'
    open(tmp, 'w', encoding='utf-8').write(s)
    os.replace(tmp, p)   # new inode: the hard-linked source file is untouched
    n += 1
print(var, 'pages rewritten:', n)
