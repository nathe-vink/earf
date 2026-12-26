(function(){var c=null,bf=0,rv=0,LK=null,P=location.pathname,D=document.documentElement,K="earf-keep";
function nop(){}
function same(f,to){var a=(f||"").split("/"),b=(to||"").split("/");return a.length===3&&b.length===3&&a[1]===b[1]}
function ss(){try{return sessionStorage}catch(x){return null}}
function drop(){try{ss().removeItem(K)}catch(x){}}
function rec(){try{return JSON.parse(ss().getItem(K))}catch(x){return null}}
function fresh(r,f){return !!r&&r.p===P&&r.f===f&&Math.abs(Date.now()-r.t)<1e4}
(function(){try{var N=navigation.activation,ty=N&&N.navigationType,r0=rec();if(!(ty==="push"||ty==="replace")||!fresh(r0,new URL(N.from.url).pathname))return;
if(!r0.z){var lk=document.createElement("link");lk.rel="expect";lk.href="#earf-parsed";lk.setAttribute("blocking","render");document.head.appendChild(lk);LK=lk;var nv=performance.getEntriesByType("navigation")[0],t0=nv&&nv.responseStart>0?nv.responseStart:performance.now(),dl=setTimeout(function(){if(!rv&&document.readyState==="loading"&&lk.parentNode){lk.parentNode.removeChild(lk);drop()}},Math.max(0,3e3-(performance.now()-t0)));
document.addEventListener("readystatechange",function(){if(document.readyState!=="loading"){clearTimeout(dl);if(lk.parentNode)lk.parentNode.removeChild(lk)}})}
function go(n){var L=n.matches&&n.matches("img[data-near]")?[n]:n.querySelectorAll?n.querySelectorAll("img[data-near]"):[],i;for(i=0;i<L.length;i++){L[i].loading="eager";L[i].decoding="sync"}}
var mo=new MutationObserver(function(ms){for(var i=0;i<ms.length;i++)for(var j=0;j<ms[i].addedNodes.length;j++)if(ms[i].addedNodes[j].nodeType===1)go(ms[i].addedNodes[j])});
mo.observe(D,{childList:true,subtree:true});document.addEventListener("readystatechange",function(){if(document.readyState!=="loading"){mo.disconnect();go(document)}});
}catch(x){}})();
document.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;if(!a)return;
c=a.closest("nav.chips")&&!e.button&&!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)?{t:Date.now(),h:a.pathname,k:e.detail===0}:null},true);
addEventListener("pageshow",function(e){if(e.persisted){bf=1;c=null;drop()}});
addEventListener("pageswap",function(e){var k=c;c=null;var A=e.activation,to=k&&k.h;
try{if(A&&A.navigationType==="traverse")k=null;else if(A&&A.entry&&A.entry.url)to=new URL(A.entry.url).pathname}catch(x){}
if(!k||Date.now()-k.t>1e4||to!==k.h||!same(P,to)||(to===P&&!(A&&A.navigationType==="replace"))){drop();return}
var n=document.querySelector("nav.chips"),b=n&&n.getBoundingClientRect();if(!b||b.bottom<=0||b.top>=innerHeight){drop();return}
var hold=false;try{hold="blocking" in HTMLLinkElement.prototype&&document.createElement("link").blocking.supports("render")===true}catch(x){hold=false}if(!hold){drop();return}
try{ss().setItem(K,JSON.stringify({f:P,p:to,t:Date.now(),c:b.top,z:scrollY<1?1:0,k:!!k.k}))}catch(x){drop()}});
function keep(c){var n=document.querySelector("nav.chips");if(!n)return;var H=1,o=null,ex=0,I=["wheel","keydown","mousedown","click"],VV=window.visualViewport,s0=VV?VV.scale:1,lt=0,
y=Math.round((n.getBoundingClientRect().top+scrollY-c)*64)/64;if(y<=0)return;
function cl(){if(!D.getAttribute("style"))D.removeAttribute("style")}
if(y>D.scrollHeight-D.clientHeight&&document.readyState==="loading")D.style.minHeight=y+D.clientHeight+"px";
function sto(v){scrollTo({top:v,left:0,behavior:"instant"});ex=scrollY}
function pin(){if(!H)return;var d=Math.round((n.getBoundingClientRect().top-c)*64)/64;if(d<-.1||d>.1)sto(scrollY+d)}
function sc(){if(H&&Math.abs(scrollY-ex)>.5)rel()}
function pz(){if(Math.abs(VV.scale-s0)>.01)rel()}
function rel(){if(!H)return;H=0;D.style.overflowAnchor="";cl();if(o)o.disconnect();removeEventListener("scroll",sc,true);if(VV)VV.removeEventListener("resize",pz);I.forEach(function(v){removeEventListener(v,rel,true)})}
function late(){if(lt)return;lt=1;pin();(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){pin();rel()},rel)}
D.style.overflowAnchor="none";sto(y);addEventListener("scroll",sc,true);if(VV)VV.addEventListener("resize",pz);I.forEach(function(v){addEventListener(v,rel,{capture:true,passive:true})});
try{o=new ResizeObserver(pin);o.observe(D)}catch(x){}function rs(){var s=document.readyState;if(s==="loading")return;if(D.style.minHeight){D.style.minHeight="";cl()}if(s==="complete"){document.removeEventListener("readystatechange",rs);late()}}
if(document.readyState==="complete")late();else document.addEventListener("readystatechange",rs)}
addEventListener("pagereveal",function(){rv=1;var f="",ty="",tr=bf,r=rec();drop();
try{var N=navigation.activation;ty=N.navigationType;if(ty==="traverse")tr=1;f=new URL(N.from.url).pathname}catch(x){try{f=new URL(document.referrer).pathname}catch(y){}}
try{var T=(performance.getEntriesByType("navigation")[0]||{}).type;if(T==="back_forward")tr=1;if(T==="reload")ty="reload"}catch(z){}
var ok=!tr&&same(f,P),arr=ok&&ty!=="reload"&&fresh(r,f);if(arr&&!r.z&&LK&&LK.parentNode&&document.readyState==="loading")arr=false;if(arr){if(!r.z)keep(r.c);if(r.k){var ch=document.querySelector("nav.chips a[aria-current]");if(ch)try{ch.focus({preventScroll:true,focusVisible:true})}catch(x){}}}})})()
