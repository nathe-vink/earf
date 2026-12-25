# Build a press-handling variant of M9: cp -al of the M9 site, then the 32 product pages (identical line 9 = the head
# script) are rewritten via write-to-temp + os.replace (the hard link is broken, M9's file is never touched).
# usage: python3 -I mkvar.py <M9 site> <out site> <VA|VB|VC|VD>
import sys, os, subprocess, hashlib
src, out, V = sys.argv[1:4]
OLD = {
 'down': 'function down(g){if(g.target!==D)return;skip();clearTimeout(tm);var l=pick(g.clientX,g.clientY,g.width,g.height);p={i:g.pointerId,l:l,w:g.width,h:g.height,u:g.pointerType==="touch"}}',
 'up': 'function up(g){if(!p||g.pointerId!==p.i)return;clearTimeout(tm);tm=setTimeout(function(){p=null;if(fin)off()},g.type==="pointercancel"?0:1e3)}',
 'clk0': 'function clk(g){if(g.type==="auxclick"&&g.button===2)return;var q=p,l,h=g.target===D;p=null;clearTimeout(tm);',
 'off': 'function off(){if(p)return;removeEventListener("pointerdown",down,true);',
}
NEW = {}
if V == 'VA':   # (a) no skip at all on mouse presses (touch/pen keep the skip in pointerdown); the click at html still skips + re-dispatches
    NEW['down'] = OLD['down'].replace('if(g.target!==D)return;skip();', 'if(g.target!==D)return;if(g.pointerType!=="mouse")skip();')
elif V == 'VB': # (b) mouse: skip at pointerup instead of pointerdown
    NEW['down'] = OLD['down'].replace('if(g.target!==D)return;skip();', 'if(g.target!==D)return;if(g.pointerType!=="mouse")skip();').replace('u:g.pointerType==="touch"}', 'u:g.pointerType==="touch",m:g.pointerType==="mouse"}')
    NEW['up'] = OLD['up'].replace('if(!p||g.pointerId!==p.i)return;clearTimeout(tm);', 'if(!p||g.pointerId!==p.i)return;if(p.m)skip();clearTimeout(tm);')
elif V == 'VC': # (c) skip in pointerdown (as M9); mouse: synthesize the click at pointerup, or at the next pointermove/mousemove with buttons==0
                #     when no release arrives; the native click that may follow is swallowed (no double)
    NEW['down'] = OLD['down'].replace('u:g.pointerType==="touch"}}', 'u:g.pointerType==="touch",m:g.pointerType==="mouse"&&g.button===0};if(p.m){addEventListener("pointermove",mv,true);addEventListener("mousemove",mv,true)}}'
        'function unmv(){removeEventListener("pointermove",mv,true);removeEventListener("mousemove",mv,true)}'
        'function fire(g,q){var l=pick(g.clientX,g.clientY,q.w,q.h),o=q.l;if(l&&o&&o!==l&&!o.contains(l)&&!l.contains(o)&&act(o)!==act(l)){while(o&&!o.contains(l))o=o.parentNode;l=o}if(l&&l!==D&&l!==document)l.dispatchEvent(new MouseEvent("click",{bubbles:true,cancelable:true,composed:true,view:window,detail:1,screenX:g.screenX,screenY:g.screenY,clientX:g.clientX,clientY:g.clientY,ctrlKey:g.ctrlKey,shiftKey:g.shiftKey,altKey:g.altKey,metaKey:g.metaKey,button:0,buttons:0}))}'
        'function mv(g){if(!p||!p.m||p.d){unmv();return}if(g.buttons!==0)return;p.d=1;unmv();clearTimeout(tm);tm=setTimeout(function(){p=null;if(fin)off()},1e3);fire(g,p)}')
    NEW['up'] = OLD['up'].replace('if(!p||g.pointerId!==p.i)return;clearTimeout(tm);', 'if(!p||g.pointerId!==p.i)return;clearTimeout(tm);if(p.m&&!p.d&&g.type==="pointerup"&&g.button===0){p.d=1;unmv();fire(g,p)}')
    NEW['clk0'] = OLD['clk0'].replace('var q=p,l,h=g.target===D;', 'var q=p,l,h=g.target===D;if(q&&q.d&&g.type==="click"){p=null;clearTimeout(tm);g.stopImmediatePropagation();g.preventDefault();if(fin)off();return}')
elif V == 'VC2': # (c) as VC, but the pointerup path is deferred (setTimeout 0) so the native click, if Chromium sends one, is
                 #     handled first as in M9; whichever comes first fires, the other is dropped (no double)
    NEW['down'] = OLD['down'].replace('u:g.pointerType==="touch"}}', 'u:g.pointerType==="touch",m:g.pointerType==="mouse"&&g.button===0};if(p.m){addEventListener("pointermove",mv,true);addEventListener("mousemove",mv,true)}}'
        'function unmv(){removeEventListener("pointermove",mv,true);removeEventListener("mousemove",mv,true)}'
        'function fire(g,q){var l=pick(g.clientX,g.clientY,q.w,q.h),o=q.l;if(l&&o&&o!==l&&!o.contains(l)&&!l.contains(o)&&act(o)!==act(l)){while(o&&!o.contains(l))o=o.parentNode;l=o}if(l&&l!==D&&l!==document)l.dispatchEvent(new MouseEvent("click",{bubbles:true,cancelable:true,composed:true,view:window,detail:1,screenX:g.screenX,screenY:g.screenY,clientX:g.clientX,clientY:g.clientY,ctrlKey:g.ctrlKey,shiftKey:g.shiftKey,altKey:g.altKey,metaKey:g.metaKey,button:0,buttons:0}))}'
        'function mv(g){if(!p||!p.m||p.d){unmv();return}if(g.buttons!==0)return;p.d=1;unmv();clearTimeout(tm);tm=setTimeout(function(){p=null;if(fin)off()},1e3);fire(g,p)}')
    NEW['up'] = OLD['up'].replace('if(!p||g.pointerId!==p.i)return;clearTimeout(tm);', 'if(!p||g.pointerId!==p.i)return;clearTimeout(tm);if(p.m&&!p.d&&g.type==="pointerup"&&g.button===0){var q=p,G={clientX:g.clientX,clientY:g.clientY,screenX:g.screenX,screenY:g.screenY,ctrlKey:g.ctrlKey,shiftKey:g.shiftKey,altKey:g.altKey,metaKey:g.metaKey};unmv();setTimeout(function(){if(!q.d){q.d=1;fire(G,q)}},0)}')
    NEW['clk0'] = OLD['clk0'].replace('var q=p,l,h=g.target===D;', 'var q=p,l,h=g.target===D;if(q&&q.d&&g.type==="click"){p=null;clearTimeout(tm);g.stopImmediatePropagation();g.preventDefault();if(fin)off();return}if(q&&h)q.d=1;')
elif V == 'VD': # (d) mouse: skip in pointerdown but deferred out of the press's dispatch (setTimeout 0)
    NEW['down'] = OLD['down'].replace('if(g.target!==D)return;skip();', 'if(g.target!==D)return;if(g.pointerType==="mouse")setTimeout(skip,0);else skip();')
else: sys.exit('unknown variant')
if os.path.exists(out): sys.exit('exists: ' + out)
os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.check_call(['cp', '-al', src, out])
n = 0; ref = None
for d in sorted(os.listdir(out)):
    dp = os.path.join(out, d)
    if not os.path.isdir(dp): continue
    for f in sorted(os.listdir(dp)):
        fp = os.path.join(dp, f)
        if not f.endswith('.html'): continue
        L = open(fp, encoding='utf-8').read().split('\n')
        if len(L) < 9 or 'function down(g)' not in L[8]: continue
        if ref is None: ref = L[8]
        assert L[8] == ref, fp
        s = L[8]
        for k, v in NEW.items():
            assert s.count(OLD[k]) == 1, (fp, k); s = s.replace(OLD[k], v)
        L[8] = s
        tmp = fp + '.tmp-mkvar'
        open(tmp, 'w', encoding='utf-8').write('\n'.join(L))
        os.replace(tmp, fp); n += 1
print(V, 'pages rewritten:', n, 'line9 md5', hashlib.md5(s.encode()).hexdigest())
