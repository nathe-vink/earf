// (M10b) ta(): Chromium's touch adjustment for a tap on a page with no pointer or touch listener (the gesture path, as
// on M7C at rest), ported from the coordinator's emu-g.js adjG (16,440 of 16,440 taps equal to Chromium on M7C and M9).
// ta(x, y, w, h, V): x, y = the pointerdown point (CSS px); w, h = its width and height. V (optional): upX, upY = the
// pointerup point (the tap is centred there); major = the largest contact diameter seen; android = Android's limits.
// Returns [element, x, y] (the click's target and point), 0 when Chromium gives no click (the aimed point is outside the
// frame), or null when it does not apply (browser zoom not 100%).
// Page knowledge: site.js adds click listeners to details.menu and button.light; M7C has no document listener (ta.D).
function ta(x, y, w, h, V) {
  var D = document, G = window, fr = Math.fround, Mt = Math;
  V = V || {};
  // browser zoom other than 100% (the limits are in DIP): no re-aim. Chrome reports outerWidth unzoomed and innerWidth
  // zoomed, so their ratio is the zoom level (a window frame adds about 1%; an emulated phone is not a zoom level)
  var zr = G.outerWidth && G.innerWidth ? G.outerWidth / G.innerWidth : 1;
  if ([0.25, 1 / 3, 0.5, 2 / 3, 0.75, 0.8, 0.9, 1.1, 1.25, 1.5, 1.75, 2, 2.5, 3, 4, 5].some(function (k) { return Mt.abs(zr / k - 1) < 0.015; })) return null;
  var and = V.android != null ? V.android : !!(navigator.userAgentData ? navigator.userAgentData.platform === "Android" : /Android/.test(navigator.userAgent));
  var Z = G.devicePixelRatio || 1;
  var t64 = function (v) { return Mt.trunc(fr(v) * 64) / 64; };
  var r64 = function (v) { v = fr(v) * 64; return (v < 0 ? -Mt.round(-v) : Mt.round(v)) / 64; };
  var gMin = and ? 20 : 25, gMax = and ? 32 : 0;
  var ux = V.upX != null ? V.upX : x, uy = V.upY != null ? V.upY : y;
  var dia = fr(V.major != null ? V.major : Mt.max(w > 0 ? w : 0, h > 0 ? h : 0));
  var side = function (c) { var l = fr(fr(c) - fr(dia / 2)); return fr(fr(l + dia) - l); };
  var gw = side(x), gh = side(y);
  gw = Mt.max(gMin, gw); gh = Mt.max(gMin, gh);
  if (gMax) { gw = Mt.min(gMax, gw); gh = Mt.min(gMax, gh); }
  var X = r64(fr(fr(ux) * Z)), Y = r64(fr(fr(uy) * Z));
  var Wd = Mt.min(Mt.max(t64(fr(gw * Z)), 20 * Z), 32 * Z), Hd = Mt.min(Mt.max(t64(fr(gh * Z)), 20 * Z), 32 * Z);
  var L = X - t64(Wd * 0.5), T = Y - t64(Hd * 0.5), R = L + Wd, B = T + Hd;
  var hx = Mt.floor(X + 0.5), hy = Mt.floor(Y + 0.5);
  var tL = Mt.floor(L), tT = Mt.floor(T), tR = Mt.ceil(R), tB = Mt.ceil(B);
  var cL = L / Z, cT = T / Z, cR = R / Z, cB = B / Z;
  var VW = G.innerWidth, VH = G.innerHeight, EPS = 1 / (64 * Z);
  var ATOMIC = /^(img|svg|video|canvas|iframe|input|button|select|textarea|object|embed|audio|progress|meter)$/i;
  var HTMLNS = "http://www.w3.org/1999/xhtml";
  var boxCache = new Map(), rawCache = new Map();
  function raw(el) {
    var b = rawCache.get(el);
    if (b) return b;
    var rs = el.getClientRects();
    b = [];
    for (var i = 0; i < rs.length; i++) b.push({ l: rs[i].left, t: rs[i].top, r: rs[i].right, b: rs[i].bottom });
    rawCache.set(el, b);
    return b;
  }
  function boxes(el) {
    var b = boxCache.get(el);
    if (b) return b;
    var rs = raw(el), snap = false;
    if (rs.length && el.namespaceURI === HTMLNS && !ATOMIC.test(el.tagName)) snap = getComputedStyle(el).display === "inline";
    b = snap ? rs.map(function (r) { return { l: Mt.floor(r.l * Z + 0.5) / Z, t: Mt.floor(r.t * Z + 0.5) / Z, r: Mt.floor(r.r * Z + 0.5) / Z, b: Mt.floor(r.b * Z + 0.5) / Z }; }) : rs;
    boxCache.set(el, b);
    return b;
  }
  // overlap and containment in layout units (device px in 1/64), as Blink compares them; client rects are float-rounded
  function dv(v) { return Mt.round(v * Z * 64) / 64; }
  function meets(q) { var l = dv(q.l), t = dv(q.t), r = dv(q.r), b = dv(q.b); return r > l && b > t && l < R && L < r && t < B && T < b; }
  function holds(q) { var l = dv(q.l), t = dv(q.t), r = dv(q.r), b = dv(q.b); return l <= L && R <= r && t <= T && B <= b; }
  function anyMeets(el) { var b = boxes(el); for (var i = 0; i < b.length; i++) if (meets(b[i])) return b[i]; return null; }
  function anyHolds(el) { var b = boxes(el); for (var i = 0; i < b.length; i++) if (holds(b[i])) return true; return false; }
  var stacks = [], inStack = new Set(), PX = VW - 0.5 - EPS, PY = VH - 0.5 - EPS;
  function sample(px, py) {
    if (!(px >= 0 && py >= 0 && px <= PX && py <= PY)) return null;
    var s = D.elementsFromPoint(px, py);
    stacks.push(s);
    for (var a = 0; a < s.length; a++) inStack.add(s[a]);
    return s;
  }
  function hittable(el) {
    var v = true;
    try { v = el.checkVisibility({ visibilityProperty: true }); } catch (e1) {}
    return v && getComputedStyle(el).pointerEvents !== "none";
  }
  function probe(q, test) {
    var ox0 = Mt.max(q.l, cL, 0), ox1 = Mt.min(q.r, cR, PX), oy0 = Mt.max(q.t, cT, 0), oy1 = Mt.min(q.b, cB, PY);
    if (!(ox1 > ox0 && oy1 > oy0)) return "off";
    var pts = [[(ox0 + ox1) / 2, (oy0 + oy1) / 2], [ox0 + EPS, oy0 + EPS], [ox1 - EPS, oy0 + EPS], [ox0 + EPS, oy1 - EPS], [ox1 - EPS, oy1 - EPS]];
    for (var a = 0; a < pts.length; a++) { var s = sample(pts[a][0], pts[a][1]); if (s && test(s)) return s; }
    return null;
  }
  var vx0 = Mt.max(cL, 0), vx1 = Mt.min(cR, PX), vy0 = Mt.max(cT, 0), vy1 = Mt.min(cB, PY);
  var i, j;
  if (vx1 > vx0 && vy1 > vy0) {
    sample(Mt.min(Mt.max(ux, vx0), vx1), Mt.min(Mt.max(uy, vy0), vy1));
    for (i = 0; i < 5; i++) for (j = 0; j < 5; j++) sample(vx0 + (vx1 - vx0) * (i + 0.5) / 5, vy0 + (vy1 - vy0) * (j + 0.5) / 5);
  }
  var all = D.getElementsByTagName("*"), off = [], texts = [], rg = D.createRange(), textRects = new Map();
  function trects(t) {
    var l = textRects.get(t);
    if (l) return l;
    rg.selectNodeContents(t);
    var rs = rg.getClientRects();
    l = [];
    for (var a = 0; a < rs.length; a++) l.push({ l: rs[a].left, t: rs[a].top, r: rs[a].right, b: rs[a].bottom });
    textRects.set(t, l);
    return l;
  }
  var M = 64 / Z;
  for (i = 0; i < all.length; i++) {
    var el = all[i], q = anyMeets(el);
    if (q && !inStack.has(el) && probe(q, function (s) { return s.indexOf(el) >= 0; }) === "off" && hittable(el)) off.push(el);
    var rb = raw(el), near = false;
    for (j = 0; j < rb.length && !near; j++) near = rb[j].l < cR + M && cL - M < rb[j].r && rb[j].t < cB + M && cT - M < rb[j].b;
    if (!near) continue;
    for (var c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType !== 3) continue;
      var tl = trects(c);
      for (j = 0; j < tl.length; j++) if (meets(tl[j])) { texts.push({ t: c, p: el, q: tl[j] }); break; }
    }
  }
  function later(a, b) { return !!(b.compareDocumentPosition(a) & 4); }
  function order(nodes, edges) {
    var indeg = new Map(), out = new Map(), res = [], avail = [];
    nodes.forEach(function (n) { indeg.set(n, 0); out.set(n, []); });
    edges.forEach(function (e) { if (indeg.has(e[0]) && indeg.has(e[1]) && e[0] !== e[1]) { out.get(e[0]).push(e[1]); indeg.set(e[1], indeg.get(e[1]) + 1); } });
    nodes.forEach(function (n) { if (!indeg.get(n)) avail.push(n); });
    while (res.length < nodes.length) {
      if (!avail.length) {
        var rest = nodes.filter(function (n) { return res.indexOf(n) < 0 && avail.indexOf(n) < 0; });
        rest.sort(function (a, b) { return later(a, b) ? -1 : 1; });
        avail.push(rest[0]); indeg.set(rest[0], 0);
      }
      var bi = 0;
      for (var a = 1; a < avail.length; a++) if (later(avail[a], avail[bi])) bi = a;
      var n = avail.splice(bi, 1)[0];
      res.push(n);
      out.get(n).forEach(function (m) { var d = indeg.get(m) - 1; indeg.set(m, d); if (d === 0 && res.indexOf(m) < 0 && avail.indexOf(m) < 0) avail.push(m); });
    }
    return res;
  }
  var cand = new Set(), edges = [];
  stacks.forEach(function (s) {
    var prev = null;
    for (var a = 0; a < s.length; a++) {
      if (!anyMeets(s[a])) continue;
      cand.add(s[a]);
      if (prev) edges.push([prev, s[a]]);
      prev = s[a];
    }
  });
  off.forEach(function (e) { cand.add(e); });
  var C = null;
  var els = order(Array.from(cand), edges);
  for (i = 0; i < els.length; i++) if (anyHolds(els[i])) { C = els[i]; els = els.slice(0, i + 1); break; }
  var kept = new Set(els), nodes = els.slice();
  texts.forEach(function (o) {
    var ok = kept.has(o.p);
    if (!ok) {
      var s = probe(o.q, function (s2) { return s2.indexOf(o.p) >= 0; });
      if (s === "off") ok = hittable(o.p) && (!C || C.contains(o.p) || (later(o.p, C) && !o.p.contains(C)));
      else ok = !!s && (!C || s.indexOf(C) < 0 || s.indexOf(o.p) < s.indexOf(C));
      if (!ok && s !== "off") {
        var q2 = o.q, ox0 = Mt.max(q2.l, cL, 0), ox1 = Mt.min(q2.r, cR, PX), oy0 = Mt.max(q2.t, cT, 0), oy1 = Mt.min(q2.b, cB, PY);
        var pts = [[(ox0 + ox1) / 2, (oy0 + oy1) / 2], [ox0 + EPS, oy0 + EPS], [ox1 - EPS, oy1 - EPS], [ox0 + EPS, oy1 - EPS], [ox1 - EPS, oy0 + EPS]];
        for (var a = 0; a < pts.length && !ok; a++) ok = D.elementFromPoint(pts[a][0], pts[a][1]) === o.p;
      }
    }
    if (ok) { nodes.push(o.t); edges.push([o.t, o.p]); }
  });
  nodes = order(nodes, edges);
  for (i = 0; i < nodes.length; i++) {
    var hb = nodes[i].nodeType === 3 ? trects(nodes[i]).some(holds) : anyHolds(nodes[i]);
    if (hb) { nodes = nodes.slice(0, i + 1); break; }
  }
  var FOCUS = "a[href],area[href],button:not(:disabled),input:not(:disabled):not([type=hidden]),select:not(:disabled),textarea:not(:disabled),[tabindex],details>summary:first-of-type,audio[controls],video[controls],[contenteditable]:not([contenteditable=false])";
  var HOV = ta.H;
  if (!HOV) {
    HOV = ta.H = [];
    (function () {
      function parts(sel) {
        var out = [], cur = "", dep = 0, comb = "";
        for (var a = 0; a < sel.length; a++) {
          var ch = sel[a];
          if (ch === "(" || ch === "[") dep++;
          else if (ch === ")" || ch === "]") dep--;
          if (!dep && /[\s>+~]/.test(ch)) { if (cur) { out.push({ c: cur, k: comb }); cur = ""; comb = " "; } if (!/\s/.test(ch)) comb = ch; continue; }
          cur += ch;
        }
        if (cur) out.push({ c: cur, k: comb });
        return out;
      }
      function strip(c) { c = c.replace(/::[\w-]+(\([^)]*\))?/g, "").replace(/:(hover|active|before|after|first-line|first-letter)(?![\w-])/g, ""); return c || "*"; }
      function join(ps) { return ps.map(function (o, a) { return (a ? (o.k === " " ? " " : " " + o.k + " ") : "") + strip(o.c); }).join(""); }
      function topSplit(t) { var out = [], cur = "", dep = 0; for (var a = 0; a < t.length; a++) { var ch = t[a]; if (ch === "(" || ch === "[") dep++; else if (ch === ")" || ch === "]") dep--; if (ch === "," && !dep) { out.push(cur.trim()); cur = ""; } else cur += ch; } if (cur.trim()) out.push(cur.trim()); return out; }
      function walk(rules) {
        for (var a = 0; a < rules.length; a++) {
          var r = rules[a];
          try {
            if (typeof CSSMediaRule !== "undefined" && r instanceof CSSMediaRule && !G.matchMedia(r.media.mediaText).matches) continue;
            if (typeof CSSSupportsRule !== "undefined" && r instanceof CSSSupportsRule && !CSS.supports(r.conditionText)) continue;
            if (r.styleSheet) { walk(r.styleSheet.cssRules); continue; }
            if (r.selectorText && /:(hover|active)(?![\w-])/.test(r.selectorText)) topSplit(r.selectorText).forEach(function (sel) {
              var ps = parts(sel);
              ps.forEach(function (p, n) {
                if (!/:(hover|active)(?![\w-])/.test(p.c)) return;
                HOV.push({ s: join(ps), a: n === ps.length - 1 ? null : join(ps.slice(0, n + 1)) });
              });
            });
            if (r.cssRules) walk(r.cssRules);
          } catch (e3) {}
        }
      }
      for (var a = 0; a < D.styleSheets.length; a++) { try { walk(D.styleSheets[a].cssRules); } catch (e4) {} }
    })();
  }
  var HS = new Set();
  (function () {
    function qsa(s) { try { return Array.from(D.querySelectorAll(s)); } catch (e2) { return []; } }
    function rel(e, s) { return e !== s && (e.contains(s) || (!!e.parentNode && e.parentNode.contains(s) && !!(e.compareDocumentPosition(s) & 4))); }
    HOV.forEach(function (h) {
      var subj = qsa(h.s);
      if (!h.a) subj.forEach(function (e) { HS.add(e); });
      else qsa(h.a).forEach(function (e) { if (subj.some(function (s) { return rel(e, s); })) HS.add(e); });
    });
  })();
  function responds(n) {
    if (n.nodeType === 9) return !!ta.D;
    if (n.nodeType !== 1) return false;
    if (n.matches(FOCUS) && n.tagName !== "IFRAME") return true;
    if (n.tagName === "LABEL" && n.control && !n.control.disabled) return true;
    if (ta.X && n.matches(ta.X)) return true;
    return HS.has(n);
  }
  function up(n) { return n.parentNode && n.parentNode.nodeType === 11 && n.parentNode.host ? n.parentNode.host : n.parentNode; }
  var respOf = new Map(), ancResp = new Set(), cands = [];
  nodes.forEach(function (n) {
    var visited = [], rn = null;
    for (var v = n; v; v = up(v)) {
      if (respOf.has(v)) { rn = respOf.get(v); break; }
      visited.push(v);
      if (responds(v)) { rn = v; for (var a = up(v); a && !ancResp.has(a); a = up(a)) ancResp.add(a); break; }
    }
    if (rn) { visited.forEach(function (v2) { respOf.set(v2, rn); }); cands.push(n); }
  });
  var subs = [];
  cands.forEach(function (n) {
    if (ancResp.has(respOf.get(n))) return;
    var qs = n.nodeType === 3 ? trects(n) : raw(n);
    qs.forEach(function (q) { subs.push({ n: n, q: q }); });
  });
  var tw = tR - tL, th = tB - tT, rsq = 0.25 * (tw * tw + th * th);
  var best = null, bestS = Infinity, sx = 0, sy = 0, thin = false;
  subs.forEach(function (s) {
    // whole device px, with a tolerance for client rects that are float-rounded (fractional device ratios)
    var q = s.q, bl = Mt.floor(q.l * Z + 1e-3), bt = Mt.floor(q.t * Z + 1e-3), br = Mt.ceil(q.r * Z - 1e-3), bb = Mt.ceil(q.b * Z - 1e-3);
    var bw = br - bl, bh = bb - bt;
    var px = Mt.min(Mt.max(hx, bl), br), py = Mt.min(Mt.max(hy, bt), bb);
    var dist = ((px - hx) * (px - hx) + (py - hy) * (py - hy)) / rsq;
    var moa = Mt.max(Mt.min(tw, bw) * Mt.min(th, bh), 1);
    var iw = Mt.max(0, Mt.min(br, tR) - Mt.max(bl, tL)), ih = Mt.max(0, Mt.min(bb, tB) - Mt.max(bt, tT));
    var score = (1 - (iw * ih) / moa) + dist;
    var snap = null, thn = false;
    if (hx >= bl && hx < br && hy >= bt && hy < bb) snap = [hx, hy];
    else if (bw > 0 && bh > 0 && iw > 0 && ih > 0) { var il = Mt.max(bl, tL), it = Mt.max(bt, tT); snap = [il + Mt.trunc(iw / 2), it + Mt.trunc(ih / 2)]; thn = Mt.min(iw, ih) <= 1; }
    if (score < bestS) { if (snap) { best = s.n; bestS = score; sx = snap[0]; sy = snap[1]; thin = thn; } }
    else if (score - bestS < 1e-6) { if (snap && best && best !== s.n && best.contains(s.n)) { best = s.n; sx = snap[0]; sy = snap[1]; thin = thn; } }
  });
  function pointHit(px, py) {
    if (!(px >= 0 && py >= 0 && px < VW && py < VH)) return null;
    if (px <= PX && py <= PY) return D.elementFromPoint(px, py);
    var r0 = null;
    for (var a = 0; a < all.length; a++) {
      var e = all[a], bb = boxes(e), inb = false, m;
      for (m = 0; m < bb.length && !inb; m++) inb = bb[m].l <= px && px < bb[m].r && bb[m].t <= py && py < bb[m].b;
      for (var cc = e.firstChild; cc && !inb; cc = cc.nextSibling) if (cc.nodeType === 3) inb = trects(cc).some(function (t) { return t.l <= px && px < t.r && t.t <= py && py < t.b; });
      if (inb && hittable(e)) r0 = e;
    }
    return r0;
  }
  // at a fractional device ratio a reach of one device pixel or less is where float-rounded client rects can tip the
  // result (the coordinator's oracle at 2.625): do nothing rather than guess
  if (best && thin && Z % 1) return 0;
  var ax = best ? sx / Z : Mt.floor(fr(fr(ux) * Z)) / Z, ay = best ? sy / Z : Mt.floor(fr(fr(uy) * Z)) / Z, res = pointHit(ax, ay);
  return res ? [res, ax, ay] : 0;
}
ta.D = 0;
ta.X = "details.menu, .fig.sw[data-twin] button.light";
