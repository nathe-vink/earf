function ta(x,y,w,h,V){
// Blink's touch adjustment (third_party/blink/renderer/core/page/touch_adjustment.cc), for a touch at x,y (CSS px) with a
// contact of w x h (CSS px). Returns [element, x, y] (the adjusted node and point, CSS px) or null (no adjustment).
V=V||{};var z=devicePixelRatio||1,d=document,R=Math.round,F=Math.floor,C=Math.ceil,M=Math.max,N=Math.min;
var hx=V.fl?F(x*z):R(x*z),hy=V.fl?F(y*z):R(y*z),mn=V.mn||12.5,hw=N(M(w/2,mn),16),hh=N(M(h/2,mn),16),X0=x-hw,X1=x+hw,Y0=y-hh,Y1=y+hh;
var tl=F(X0*z),tt=F(Y0*z),tr=C(X1*z),tb=C(Y1*z),tw=tr-tl,th=tb-tt;
// the list-based hit test of the touch rect: front to back at each point, down to the first box that holds the whole rect
var seen=new Set,L=[],i,j,k,a,e,b,xs=[],ys=[],s=V.st||1;for(i=X0+.01;i<X1;i+=s)xs.push(i);xs.push(X1-.01);for(j=Y0+.01;j<Y1;j+=s)ys.push(j);ys.push(Y1-.01);
// one list in front-to-back order: the stacks at every point merged (a node before the ones it is in front of anywhere),
// unrelated nodes in reverse document order; it ends at the first node whose box holds the whole rect (Blink stops there)
var aft=new Map,ind=new Map;for(i=0;i<xs.length;i++)for(j=0;j<ys.length;j++){a=d.elementsFromPoint(xs[i],ys[j]);
for(k=0;k<a.length;k++){e=a[k];if(!seen.has(e)){seen.add(e);L.push(e);aft.set(e,new Set);ind.set(e,0)}if(k){b=aft.get(a[k-1]);if(!b.has(e)){b.add(e);ind.set(e,ind.get(e)+1)}}}}
L.sort(function(p,q){return p===q?0:p.compareDocumentPosition(q)&4?1:-1});var O=[],Z=L.filter(function(n){return !ind.get(n)});
while(Z.length){e=Z.shift();O.push(e);aft.get(e).forEach(function(n){ind.set(n,ind.get(n)-1);if(!ind.get(n)){Z.push(n);Z.sort(function(p,q){return p.compareDocumentPosition(q)&4?1:-1})}})}
for(i=0;i<L.length;i++)if(O.indexOf(L[i])<0)O.push(L[i]);L=[];for(i=0;i<O.length;i++){L.push(O[i]);b=O[i].getBoundingClientRect();if(b.left<=X0&&b.top<=Y0&&b.right>=X1&&b.bottom>=Y1)break}
// text nodes: their boxes can reach past their element's (a big font on a short line); one that meets the rect and is
// not covered there joins the list, just in front of its nearest listed ancestor
var QM=new Map,tw_=d.createTreeWalker(d.body,4),tn,pe,pb,rg,rs,q2,st,f,m;
while((tn=tw_.nextNode())){if(!/\S/.test(tn.data))continue;pe=tn.parentElement;if(!pe)continue;pb=pe.getBoundingClientRect();if(pb.right<X0-80||pb.left>X1+80||pb.bottom<Y0-80||pb.top>Y1+80)continue;
rg=d.createRange();rg.selectNodeContents(tn);rs=rg.getClientRects();for(k=0;k<rs.length;k++){q2=rs[k];if(!(q2.right>X0&&q2.left<X1&&q2.bottom>Y0&&q2.top<Y1))continue;
st=d.elementsFromPoint((M(q2.left,X0)+N(q2.right,X1))/2,(M(q2.top,Y0)+N(q2.bottom,Y1))/2);f=null;for(m=0;m<st.length;m++)if(st[m]===pe||!pe.contains(st[m])){f=st[m];break}
if(f&&(f===pe||f.contains(pe))&&getComputedStyle(pe).visibility==="visible"){QM.set(tn,rs);for(m=0;m<L.length;m++)if(L[m].contains(tn))break;L.splice(m,0,tn);break}}}
// responders: what Blink's NodeRespondsToTapGesture accepts on these pages
var H=ta.H;if(!H){H=[];try{[].forEach.call(d.styleSheets,function S(t){[].forEach.call(t.cssRules||[],function(r){if(r.cssRules&&!r.selectorText){if(!r.media||matchMedia(r.media.mediaText).matches)S(r);return}
(r.selectorText||"").split(",").forEach(function(x){var m=x.search(/:(hover|active)/),n;if(m<0)return;n=x.slice(m).search(/[\s>+~]/);x=(n<0?x:x.slice(0,m+n)).replace(/::[a-z-]+|:(hover|active)/g,"");if(x.trim())H.push(x.trim())})})})}catch(x){}ta.H=H=H.join(",")||"x-none"}
function resp(n){if(n===d)return !!ta.D;if(n.nodeType!==1)return false;var t=n.tagName;
if((t==="A"||t==="AREA")&&n.hasAttribute("href"))return true;if(/^(BUTTON|INPUT|SELECT|TEXTAREA)$/.test(t))return !n.disabled&&n.type!=="hidden";
if(t==="LABEL"||t==="IFRAME")return t==="LABEL";if(t==="SUMMARY")return !!(n.parentElement&&n.parentElement.tagName==="DETAILS"&&n.parentElement.querySelector(":scope>summary")===n);
if(n.hasAttribute("tabindex")||n.isContentEditable||n.hasAttribute("onclick")||(ta.X&&n.matches(ta.X)))return true;try{return n.matches(H)}catch(x){return false}}
var map=new Map,anc=new Set,cand=[],v,r,u;
for(i=0;i<L.length;i++){var vis=[];r=null;for(v=L[i];v;v=v.parentNode){if(map.has(v)){r=map.get(v);break}vis.push(v);if(resp(v)){r=v;for(u=v.parentNode;u;u=u.parentNode){if(anc.has(u))break;anc.add(u)}break}}
if(r){for(j=0;j<vis.length;j++)map.set(vis[j],r);cand.push(L[i])}}
var best=Infinity,bn=null,bx=0,by=0,bk=0,rad=.25*(tw*tw+th*th),BC=new Map;
for(i=0;i<cand.length;i++){if(anc.has(map.get(cand[i])))continue;var q=QM.get(cand[i])||cand[i].getClientRects(),cc=cand[i].nodeType===1?cand[i]:cand[i].parentElement;cc=cc.closest("a[href],button,summary,label,input,select,textarea,[tabindex]")||d;
for(j=0;j<q.length;j++){var l=F(q[j].left*z),t=F(q[j].top*z),rr=C(q[j].right*z),bb=C(q[j].bottom*z),rw=rr-l,rh=bb-t;if(rw<=0||rh<=0)continue;
var cx=N(M(hx,l),rr),cy=N(M(hy,t),bb),dist=((cx-hx)*(cx-hx)+(cy-hy)*(cy-hy))/rad,mo=M(N(tw,rw)*N(th,rh),1),
ia=M(0,N(rr,tr)-M(l,tl))*M(0,N(bb,tb)-M(t,tt)),sc=1-ia/mo+dist,px,py,ok;
if(hx>=l&&hx<rr&&hy>=t&&hy<bb){ok=1;px=hx;py=hy}else if(N(rr,tr)>M(l,tl)&&N(bb,tb)>M(t,tt)){ok=2;var il=M(l,tl),it=M(t,tt);px=il+F((N(rr,tr)-il)/2);py=it+F((N(bb,tb)-it)/2)}else ok=0;
if(ok&&N(px-l,rr-1-px,py-t,bb-1-py)<(ok===1?(V.e1||0):(V.edge==null?3:V.edge)))ok=3;
if(ok&&!(BC.get(cc)<=sc))BC.set(cc,sc);if(sc<best){if(ok){best=sc;bn=cand[i];bx=px;by=py;bk=ok}}else if(sc-best<1e-6&&ok&&bn&&bn!==cand[i]&&bn.contains(cand[i])){bn=cand[i];bx=px;by=py;bk=ok}}}
// two controls whose scores are this close: Chromium's own geometry (pixel snapping we cannot see) can go either way;
// rather than guess, no target (0)
if(bn&&BC.size>1){var bc=(bn.nodeType===1?bn:bn.parentElement).closest("a[href],button,summary,label,input,select,textarea,[tabindex]")||d;var amb=V.amb==null?.03:V.amb;var hit=0;
BC.forEach(function(v,k2){if(k2!==bc&&v-best<amb)hit=1});if(hit)return 0}
// Chromium clicks what is under the adjusted point; when that point sits on a thin overlap at the target's edge, a
// rounding we cannot see decides: no target (0)
if(!bn)return null;if(bk===3)return 0;var at=d.elementFromPoint(bx/z,by/z);return [at||(bn.nodeType===1?bn:bn.parentElement),bx/z,by/z]}
