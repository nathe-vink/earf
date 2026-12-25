(function(){var c=null,bf=0,P=location.pathname,D=document.documentElement,K="earf-keep",
WN=!!(navigator.userAgentData&&navigator.userAgentData.platform==="Windows"||/Windows/.test(navigator.userAgent)),CH=!!(navigator.userAgentData&&navigator.userAgentData.brands&&navigator.userAgentData.brands.some(function(b){return /Chromium/.test(b.brand)}));
function nop(){}
function same(f,to){var a=(f||"").split("/"),b=(to||"").split("/");return a.length===3&&b.length===3&&a[1]===b[1]&&f!==to}
function hush(t){try{t.ready["catch"](nop);t.finished["catch"](nop);t.updateCallbackDone["catch"](nop)}catch(x){}}
function ss(){try{return sessionStorage}catch(x){return null}}
function drop(){try{ss().removeItem(K)}catch(x){}}
function rec(){try{return JSON.parse(ss().getItem(K))}catch(x){return null}}
function fresh(r,f){return !!r&&r.p===P&&r.f===f&&Math.abs(Date.now()-r.t)<1e4}
var Q="a[href],button,summary,label,input,select,textarea,[tabindex]:not([tabindex='-1'])",F="a[href],button,summary,input,select,textarea,[tabindex],[contenteditable]",R1=0,PB=null,PE=["pointerdown","mousedown","pointerup","mouseup","click","auxclick"];
function act(l){return l&&l.closest?l.closest(Q):null}
function cat(o,l,dx,dy){if(!o||!l)return l&&l!==D&&l!==document?l:null;if((Math.abs(dx)>=4||Math.abs(dy)>=4)&&o.closest&&o.closest("a[href],img,[draggable=true]"))return null;while(o&&!o.contains(l))o=o.parentNode;return o&&o!==D&&o!==document?o:null}
function fv(o){o.focus({preventScroll:true,focusVisible:false});function k(e){removeEventListener("keydown",k,true);if(document.activeElement===o){o.blur();o.focus({preventScroll:true,focusVisible:true})}}addEventListener("keydown",k,true)}
function foc(l){var o=l&&l.closest?l.closest(F):null,v=document.activeElement;if(o)fv(o);else if(v&&v!==document.body&&v.blur)v.blur()}
function fire(l,g,x,y){l.dispatchEvent(new MouseEvent(g.type==="auxclick"&&g.button===1&&l.closest("a[href]")?"click":g.type,{bubbles:true,cancelable:true,composed:true,view:window,detail:g.detail,screenX:g.screenX,screenY:g.screenY,clientX:x,clientY:y,ctrlKey:g.ctrlKey,shiftKey:g.shiftKey,altKey:g.altKey,metaKey:g.metaKey,button:g.button,buttons:g.buttons}))}
function pre(e){if(R1||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.stopImmediatePropagation();e.preventDefault();var m=Math.max(e.width||0,e.height||0);if(e.type==="pointerdown")PB={i:e.pointerId,x:e.clientX,y:e.clientY,ux:e.clientX,uy:e.clientY,mj:m,u:e.pointerType==="touch",g:null};else if(PB&&e.pointerId===PB.i&&e.type==="pointerup"){PB.ux=e.clientX;PB.uy=e.clientY;PB.mj=Math.max(PB.mj,m)}else if(e.type==="click"&&PB)PB.g=e}
(function(){try{var N=navigation.activation,ty=N&&N.navigationType;if(!(ty==="push"||ty==="replace")||!fresh(rec(),new URL(N.from.url).pathname))return;
function go(n){var L=n.matches&&n.matches("img[data-near]")?[n]:n.querySelectorAll?n.querySelectorAll("img[data-near]"):[],i;for(i=0;i<L.length;i++){L[i].loading="eager";L[i].decoding="sync"}}
var mo=new MutationObserver(function(ms){for(var i=0;i<ms.length;i++)for(var j=0;j<ms[i].addedNodes.length;j++)if(ms[i].addedNodes[j].nodeType===1)go(ms[i].addedNodes[j])});
mo.observe(D,{childList:true,subtree:true});document.addEventListener("readystatechange",function(){if(document.readyState!=="loading"){mo.disconnect();go(document)}});
PE.forEach(function(v){addEventListener(v,pre,true)})}catch(x){}})();
document.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;if(!a)return;
c=a.closest("nav.chips")&&!e.button&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)?{t:Date.now(),h:a.pathname}:null},true);
addEventListener("pageshow",function(e){if(e.persisted){bf=1;c=null;drop()}});
addEventListener("pageswap",function(e){var t=e.viewTransition;if(t)hush(t);var k=c;c=null;var A=e.activation,to=k&&k.h;
try{if(A&&A.navigationType==="traverse")k=null;else if(A&&A.entry&&A.entry.url)to=new URL(A.entry.url).pathname}catch(x){}
if(!k||Date.now()-k.t>1e4||to!==k.h||!same(P,to)){drop();if(t)t.skipTransition();return}
var n=document.querySelector("nav.chips"),b=n&&n.getBoundingClientRect();if(!b||b.bottom<=0||b.top>=innerHeight){drop();if(t)t.skipTransition();return}
try{ss().setItem(K,JSON.stringify({f:P,p:to,t:Date.now(),c:b.top}))}catch(x){drop();if(t)t.skipTransition()}});
function keep(c){var n=document.querySelector("nav.chips");if(!n)return;var H=1,o=null,ex=0,I=["wheel","keydown","mousedown","click"],VV=window.visualViewport,lt=0,
y=Math.round((n.getBoundingClientRect().top+scrollY-c)*64)/64;if(y<=0)return;
function cl(){if(!D.getAttribute("style"))D.removeAttribute("style")}
if(y>D.scrollHeight-D.clientHeight&&document.readyState==="loading")D.style.minHeight=y+D.clientHeight+"px";
function sto(v){scrollTo({top:v,left:0,behavior:"instant"});ex=scrollY}
function pin(){if(!H)return;var d=Math.round((n.getBoundingClientRect().top-c)*64)/64;if(d<-.1||d>.1)sto(scrollY+d)}
function sc(){if(H&&Math.abs(scrollY-ex)>.5)rel()}
function rel(){if(!H)return;H=0;D.style.overflowAnchor="";cl();if(o)o.disconnect();removeEventListener("scroll",sc,true);if(VV)VV.removeEventListener("resize",rel);I.forEach(function(v){removeEventListener(v,rel,true)})}
function late(){if(lt)return;lt=1;pin();(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){pin();rel()},rel)}
D.style.overflowAnchor="none";sto(y);addEventListener("scroll",sc,true);if(VV)VV.addEventListener("resize",rel);I.forEach(function(v){addEventListener(v,rel,{capture:true,passive:true})});
try{o=new ResizeObserver(pin);o.observe(D)}catch(x){}function rs(){var s=document.readyState;if(s==="loading")return;if(D.style.minHeight){D.style.minHeight="";cl()}if(s==="complete"){document.removeEventListener("readystatechange",rs);late()}}
if(document.readyState==="complete")late();else document.addEventListener("readystatechange",rs)}
function dbl(){var t0=Date.now();function g(e){if(Date.now()-t0>600){removeEventListener("click",g,true);return}var a=e.target&&e.target.closest?e.target.closest("nav.chips a[aria-current]"):null;
if(a&&!e.button&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)){e.preventDefault();e.stopImmediatePropagation()}}addEventListener("click",g,true)}
function hold(t){var W=[],i,b,im=document.images;for(i=0;i<im.length;i++){b=im[i].getBoundingClientRect();if(b.width&&b.height&&b.bottom>0&&b.top<innerHeight&&b.right>0&&b.left<innerWidth&&!/\.svg([?#]|$)/.test(im[i].currentSrc||im[i].src))W.push(im[i])}
if(!W.length)return;var hc=D.hasAttribute("class"),dn=0;function go(){if(dn)return;dn=1;D.classList.remove("vt-wait");if(!hc&&!D.className)D.removeAttribute("class")}
D.classList.add("vt-wait");Promise.all(W.map(function(x){var u=/url\("?(data:[^")]+)/.exec(getComputedStyle(x).backgroundImage),q;if(u){q=new Image;q.src=u[1];q=q.decode?q.decode()["catch"](nop):0}return Promise.all([x.decode?x.decode()["catch"](nop):0,q])})).then(go,go);setTimeout(go,150);try{t.finished.then(go,go)}catch(x){go()}}
addEventListener("pagereveal",function(e){var t=e.viewTransition;if(t)hush(t);var f="",ty="",tr=bf,r=rec();drop();
try{var N=navigation.activation;ty=N.navigationType;if(ty==="traverse")tr=1;f=new URL(N.from.url).pathname}catch(x){try{f=new URL(document.referrer).pathname}catch(y){}}
try{var T=(performance.getEntriesByType("navigation")[0]||{}).type;if(T==="back_forward")tr=1;if(T==="reload")ty="reload"}catch(z){}
R1=1;PE.forEach(function(v){removeEventListener(v,pre,true)});
var ok=!tr&&same(f,P),arr=ok&&ty!=="reload"&&fresh(r,f);if(arr){keep(r.c);dbl()}
if(PB&&PB.g){var g0=PB.g,a0=PB.u&&CH&&typeof ta==="function"?ta(PB.x,PB.y,PB.mj,PB.mj,{upX:PB.ux,upY:PB.uy,major:PB.mj}):null,l0=a0===0?null:a0?a0[0]:document.elementFromPoint(PB.ux,PB.uy);PB=null;if(t){t.skipTransition();t=null}
if(l0&&l0!==D){if(CH)foc(l0);fire(l0,g0,a0?a0[1]:g0.clientX,a0?a0[2]:g0.clientY)}}
if(PB&&!PB.u){var q0=PB,tt=t,ck=function(g){if(g.pointerId!==q0.i||g.button)return;removeEventListener("click",ck,true);if(tt)try{tt.skipTransition()}catch(x){}g.stopImmediatePropagation();g.preventDefault();var l=document.elementFromPoint(g.clientX,g.clientY),o=document.elementFromPoint(q0.x,q0.y);if(CH)foc(o);l=cat(o,l,g.clientX-q0.x,g.clientY-q0.y);if(l)fire(l,g,g.clientX,g.clientY)};
addEventListener("click",ck,true);setTimeout(function(){removeEventListener("click",ck,true)},3e3)}PB=null;
if(!t)return;if(!ok){t.skipTransition();return}if(arr)hold(t);(window.requestIdleCallback||setTimeout)(function(){if(typeof ta==="function")try{ta(-99,-99,2,2)}catch(x){}});
var p=null,fin=0,tm=0,tm2=0,EV=["pointerdown","mousedown","pointermove","pointerup","pointercancel","click","auxclick"],FN=[down,md,mv,up,up,clk,clk];
function skip(){try{t.skipTransition()}catch(x){}}
function off(){if(p)return;clearTimeout(tm2);EV.forEach(function(v,i){removeEventListener(v,FN[i],true)})}
function down(g){p=null;clearTimeout(tm);if(g.target!==D)return;var u=g.pointerType==="touch",m=g.pointerType==="mouse";if(!m||g.button===2&&!WN)skip();p={i:g.pointerId,x:g.clientX,y:g.clientY,ux:g.clientX,uy:g.clientY,mj:Math.max(g.width||0,g.height||0),u:u,m:m,b:g.button,l:m&&g.button===2&&!WN?document.elementFromPoint(g.clientX,g.clientY):null}}
function md(g){if(g.target===D&&p&&p.m){g.preventDefault();if(p.b===2&&CH&&!WN)foc(p.l)}}
function mv(g){if(p&&p.u&&g.pointerId===p.i){p.mj=Math.max(p.mj,g.width||0,g.height||0);p.ux=g.clientX;p.uy=g.clientY}}
function up(g){if(!p||g.pointerId!==p.i)return;clearTimeout(tm);if(g.type==="pointerup"){p.ux=g.clientX;p.uy=g.clientY;if(p.m&&p.b===2&&WN){skip();if(CH)foc(document.elementFromPoint(p.x,p.y))}}
tm=setTimeout(function(){p=null;if(fin)off()},g.type==="pointercancel"?0:300)}
function stop(g){skip();g.stopImmediatePropagation();g.preventDefault()}
function clk(g){if(g.type==="auxclick"&&g.button!==1)return;var q=p&&g.pointerId===p.i?p:null,l,o,a2;if(q){p=null;clearTimeout(tm)}
if(q&&q.u){a2=CH&&typeof ta==="function"?ta(q.x,q.y,q.mj,q.mj,{upX:q.ux,upY:q.uy,major:q.mj}):null;
if(a2===0)stop(g);else if(a2){if(g.target===D||act(a2[0])!==act(g.target)){stop(g);foc(a2[0]);fire(a2[0],g,a2[1],a2[2])}}
else if(g.target===D){stop(g);l=document.elementFromPoint(q.ux,q.uy);if(l&&l!==D)fire(l,g,g.clientX,g.clientY)}}
else if(g.target===D){stop(g);l=document.elementFromPoint(g.clientX,g.clientY);o=q?document.elementFromPoint(q.x,q.y):null;if(q&&q.m&&CH)foc(o);
l=q?cat(o,l,g.clientX-q.x,g.clientY-q.y):l&&l!==D&&l!==document?l:null;if(l)fire(l,g,g.clientX,g.clientY)}
if(fin)off()}
EV.forEach(function(v,i){addEventListener(v,FN[i],true)});
function end(){fin=1;off();if(p)tm2=setTimeout(function(){p=null;off()},1e3)}try{t.finished.then(end,end)}catch(x){end()}})})()
