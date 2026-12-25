// emu-g.js (gesture-path oracle): Blink's touch adjustment for a touch tap on a page with NO pointer or touch listener
// (the gesture path), as a JavaScript port for use in a page. A copy of emu.js (m10-oracle, the pointerdown path) with
// only the rect changed. On a page without pointer/touch listeners (and without a CSS touch-action region under the
// touch) the touch events never reach the renderer, so there is no pointerdown adjustment to reuse; the GestureTap does
// its own rect-based adjustment (EventHandler::HitTestResultForGestureEvent) from the gesture's tap area:
//   - tap area = a SQUARE of side = the largest touch major seen before the up (touch major = 2 x max(radiusX,
//     radiusY)), clamped by the gesture provider to [min_gesture_bounds_length, max_gesture_bounds_length]:
//     Aura (Linux, Windows, ChromeOS; the gate's headless Chromium) min 25 (default_radius), no max;
//     Android min 20, max 32 (gesture_configuration_android.cc);
//     then Blink's GetHitTestRectForAdjustment clamps it again to 20..32 DIP per axis (x device ratio, layout units).
//     So on Aura: reach = clamp(max(rx, ry), 12.5, 16) CSS px; on Android: clamp(max(rx, ry), 10, 16).
//   - centred on the GestureTap's position = the touch-UP point (the last touchMove), rounded to 1/64 device px;
//     the hotspot is that point rounded half up to whole device px. (The pointer path centres on the touch-down point.)
//   - candidates, scores, SnapTo and the final point hit test are the same Blink code as the pointer path (unchanged).
// ONE self-contained function. adjG(x, y, w, h, opts): x, y, w, h = what a pointerdown listener sees (clientX, clientY,
// width, height; width/height = 2 x the touch radii). opts (all optional):
//   min: the gesture minimum length in DIP (default 25 = Aura/Linux; Android: 20)
//   max: the gesture maximum length in DIP (default 0 = none, Aura/Linux; Android: 32)
//   android: true sets min 20, max 32
//   upX, upY: the touch-up point (pointerup clientX/Y) when the finger moved within slop before lifting (default x, y)
//   major: the largest contact diameter seen before the up (max over pointerdown/pointermove width and height;
//          default max(w, h))
//   pointerType: 'mouse' or 'pen' = no adjustment (elementFromPoint at x, y); default 'touch'
// Returns the element the tap's click targets, or null when there is no click (the adjusted point is outside the
// viewport, as Chromium then gives no click).
// Page knowledge (cannot be read from script): event listeners. Blink counts click/mousedown/mouseup/DOMActivate/
// mousemove/mouseover/mouseout listeners on the node itself (window is not a node). EARF: site.js adds a click listener
// on each details.menu and on button.light (a button anyway); the M8D/M9 head script adds a capture click listener on
// document (detected below from inline scripts; window.__adjDocResponds = true/false overrides the detection).
// :hover/:active subjects are derived at run time from the page's style sheets. Set window.__adjDebug = true to get the
// hit list, candidates and scores of the last call in window.__adjLast.
function adjG(x, y, w, h, opts) {
  var D = document, G = window, fr = Math.fround;
  opts = opts || {};
  if (opts.pointerType === 'mouse' || opts.pointerType === 'pen') return D.elementFromPoint(x, y);
  var Z = G.devicePixelRatio || 1; // layout units (device px) per CSS px; page zoom and pinch scale assumed 1
  var trunc64 = function (v) { return Math.trunc(fr(v) * 64) / 64; }; // LayoutUnit(float)
  var round64 = function (v) { v = fr(v) * 64; return (v < 0 ? -Math.round(-v) : Math.round(v)) / 64; }; // FromFloatRound
  var gMin = opts.min != null ? opts.min : (opts.android ? 20 : 25), gMax = opts.max != null ? opts.max : (opts.android ? 32 : 0);
  var ux = opts.upX != null ? opts.upX : x, uy = opts.upY != null ? opts.upY : y; // the GestureTap's position

  // 1. The rect. GestureProvider::GetBoundingBox for a tap: a square of the largest touch major before the up, at the
  // touch-down point (float math), then ClampBoundingBox(min, max); only its size reaches Blink (data.tap.width/height),
  // scaled to device px; then GetHitTestRectForAdjustment(LayoutUnit(size)) clamps 20..32 DIP; centred on the tap point.
  var dia = fr(opts.major != null ? opts.major : Math.max(w > 0 ? w : 0, h > 0 ? h : 0));
  var side = function (c) { var l = fr(fr(c) - fr(dia / 2)); return fr(fr(l + dia) - l); };
  var gw = side(x), gh = side(y);
  if (gMin) { gw = Math.max(gMin, gw); gh = Math.max(gMin, gh); }
  if (gMax) { gw = Math.min(gMax, gw); gh = Math.min(gMax, gh); }
  var X = round64(fr(fr(ux) * Z)), Y = round64(fr(fr(uy) * Z));
  var Wd = Math.min(Math.max(trunc64(fr(gw * Z)), 20 * Z), 32 * Z), Hd = Math.min(Math.max(trunc64(fr(gh * Z)), 20 * Z), 32 * Z);
  if (!(Wd > 0) || !(Hd > 0)) return D.elementFromPoint(ux, uy); // an empty tap area: no adjustment
  var L = X - trunc64(Wd * 0.5), T = Y - trunc64(Hd * 0.5), R = L + Wd, B = T + Hd; // HitTestLocation rect (device px)
  var hx = Math.floor(X + 0.5), hy = Math.floor(Y + 0.5); // touch_hotspot = ToRoundedPoint(rect centre)
  var tL = Math.floor(L), tT = Math.floor(T), tR = Math.ceil(R), tB = Math.ceil(B); // touch_rect = enclosing int rect
  var cL = L / Z, cT = T / Z, cR = R / Z, cB = B / Z; // the same rect in CSS px (exact: binary fractions)
  var VW = G.innerWidth, VH = G.innerHeight, EPS = 1 / (64 * Z);
  var dbg = G.__adjDebug ? { rect: [cL, cT, cR, cB], hot: [hx / Z, hy / Z] } : null;

  // 2. Geometry of an element's own hit-test boxes (inline boxes are pixel-snapped for hit testing, as Blink does).
  var ATOMIC = /^(img|svg|video|canvas|iframe|input|button|select|textarea|object|embed|audio|progress|meter)$/i;
  var HTMLNS = 'http://www.w3.org/1999/xhtml';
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
    if (rs.length && el.namespaceURI === HTMLNS && !ATOMIC.test(el.tagName)) snap = getComputedStyle(el).display === 'inline';
    b = snap ? rs.map(function (r) { return { l: Math.floor(r.l * Z + 0.5) / Z, t: Math.floor(r.t * Z + 0.5) / Z, r: Math.floor(r.r * Z + 0.5) / Z, b: Math.floor(r.b * Z + 0.5) / Z }; }) : rs;
    boxCache.set(el, b);
    return b;
  }
  function meets(q) { return q.r > q.l && q.b > q.t && q.l < cR && cL < q.r && q.t < cB && cT < q.b; } // strict overlap
  function holds(q) { return q.l <= cL && cR <= q.r && q.t <= cT && cB <= q.b; } // contains the whole rect
  function anyMeets(el) { var b = boxes(el); for (var i = 0; i < b.length; i++) if (meets(b[i])) return b[i]; return null; }
  function anyHolds(el) { var b = boxes(el); for (var i = 0; i < b.length; i++) if (holds(b[i])) return true; return false; }

  // 3. The list-based hit test of the rect, emulated: elementsFromPoint stacks (top-most first, penetrating) at points
  // inside the rect, merged into one hit-test order; it stops at (and includes) the first node whose box contains the
  // whole rect. Points: a 5x5 grid over the part of the rect elementsFromPoint answers for, plus, for every element or
  // text whose box meets the rect, points inside that overlap until it shows up in a stack. elementsFromPoint answers
  // only for points that round into the viewport (x < innerWidth - 0.5, y < innerHeight - 0.5); Blink's rect hit test
  // also reaches what lies outside it, so there hit-testability comes from style and order from the document.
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
    return v && getComputedStyle(el).pointerEvents !== 'none';
  }
  function probe(q, test) { // stacks at points inside q and the rect until test(stack); 'off' when that overlap is unanswerable
    var ox0 = Math.max(q.l, cL, 0), ox1 = Math.min(q.r, cR, PX), oy0 = Math.max(q.t, cT, 0), oy1 = Math.min(q.b, cB, PY);
    if (!(ox1 > ox0 && oy1 > oy0)) return 'off';
    var pts = [[(ox0 + ox1) / 2, (oy0 + oy1) / 2], [ox0 + EPS, oy0 + EPS], [ox1 - EPS, oy0 + EPS], [ox0 + EPS, oy1 - EPS], [ox1 - EPS, oy1 - EPS]];
    for (var a = 0; a < pts.length; a++) { var s = sample(pts[a][0], pts[a][1]); if (s && test(s)) return s; }
    return null;
  }
  var vx0 = Math.max(cL, 0), vx1 = Math.min(cR, PX), vy0 = Math.max(cT, 0), vy1 = Math.min(cB, PY);
  var i, j;
  if (vx1 > vx0 && vy1 > vy0) {
    sample(Math.min(Math.max(ux, vx0), vx1), Math.min(Math.max(uy, vy0), vy1));
    for (i = 0; i < 5; i++) for (j = 0; j < 5; j++) sample(vx0 + (vx1 - vx0) * (i + 0.5) / 5, vy0 + (vy1 - vy0) * (j + 0.5) / 5);
  }
  var all = D.getElementsByTagName('*'), off = [], texts = [], rg = D.createRange(), textRects = new Map();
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
  var M = 64 / Z; // a text's fragments can overflow its element's box (glyphs taller than the line): look 64 device px around
  for (i = 0; i < all.length; i++) {
    var el = all[i], q = anyMeets(el);
    if (q && !inStack.has(el) && probe(q, function (s) { return s.indexOf(el) >= 0; }) === 'off' && hittable(el)) off.push(el);
    var rb = raw(el), near = false;
    for (j = 0; j < rb.length && !near; j++) near = rb[j].l < cR + M && cL - M < rb[j].r && rb[j].t < cB + M && cT - M < rb[j].b;
    if (!near) continue;
    for (var c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType !== 3) continue;
      var tl = trects(c);
      for (j = 0; j < tl.length; j++) if (meets(tl[j])) { texts.push({ t: c, p: el, q: tl[j] }); break; }
    }
  }
  // the merged hit-test order: stack order where two nodes share a stack, else reverse document order
  function later(a, b) { return !!(b.compareDocumentPosition(a) & 4); } // a follows b in document order
  function order(nodes, edges) {
    var indeg = new Map(), out = new Map(), res = [], avail = [];
    nodes.forEach(function (n) { indeg.set(n, 0); out.set(n, []); });
    edges.forEach(function (e) { if (indeg.has(e[0]) && indeg.has(e[1]) && e[0] !== e[1]) { out.get(e[0]).push(e[1]); indeg.set(e[1], indeg.get(e[1]) + 1); } });
    nodes.forEach(function (n) { if (!indeg.get(n)) avail.push(n); });
    while (res.length < nodes.length) {
      if (!avail.length) { // a cycle (inconsistent stacks): release the latest node in document order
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
  var C = null; // the stop: first element in hit order whose box contains the whole rect
  var els = order(Array.from(cand), edges);
  for (i = 0; i < els.length; i++) if (anyHolds(els[i])) { C = els[i]; els = els.slice(0, i + 1); break; }
  var kept = new Set(els), nodes = els.slice();
  // texts whose fragments meet the rect where the hit test reaches them, above the stop (children come before parents)
  texts.forEach(function (o) {
    var ok = kept.has(o.p);
    if (!ok) {
      var s = probe(o.q, function (s2) { return s2.indexOf(o.p) >= 0; });
      if (s === 'off') ok = hittable(o.p) && (!C || C.contains(o.p) || (later(o.p, C) && !o.p.contains(C)));
      else ok = !!s && (!C || s.indexOf(C) < 0 || s.indexOf(o.p) < s.indexOf(C));
      if (!ok && s !== 'off') { // glyphs above or below their element's box: Blink's rect hit test and its plain point
        // hit test reach them, elementsFromPoint (list-based, point) does not; elementFromPoint does
        var q2 = o.q, ox0 = Math.max(q2.l, cL, 0), ox1 = Math.min(q2.r, cR, PX), oy0 = Math.max(q2.t, cT, 0), oy1 = Math.min(q2.b, cB, PY);
        var pts = [[(ox0 + ox1) / 2, (oy0 + oy1) / 2], [ox0 + EPS, oy0 + EPS], [ox1 - EPS, oy1 - EPS], [ox0 + EPS, oy1 - EPS], [ox1 - EPS, oy0 + EPS]];
        for (var a = 0; a < pts.length && !ok; a++) ok = D.elementFromPoint(pts[a][0], pts[a][1]) === o.p;
      }
    }
    if (ok) { nodes.push(o.t); edges.push([o.t, o.p]); }
  });
  nodes = order(nodes, edges);
  for (i = 0; i < nodes.length; i++) { // the stop can also be a text whose fragment holds the whole rect
    var hb = nodes[i].nodeType === 3 ? trects(nodes[i]).some(holds) : anyHolds(nodes[i]);
    if (hb) { nodes = nodes.slice(0, i + 1); break; }
  }

  // 4. Responders (NodeRespondsToTapGesture): click/mouse listeners, mouse-focusable, editable, :hover/:active styles.
  var DOCR = typeof G.__adjDocResponds === 'boolean' ? G.__adjDocResponds : Array.prototype.some.call(D.scripts, function (s) {
    return !s.src && /document\.addEventListener\(\s*["'](click|mousedown|mouseup|mousemove|mouseover|mouseout|DOMActivate)["']/.test(s.textContent);
  });
  var LISTEN = 'details.menu, .fig.sw[data-twin] button.light';
  var FOCUS = 'a[href],area[href],button:not(:disabled),input:not(:disabled):not([type=hidden]),select:not(:disabled),textarea:not(:disabled),[tabindex],details>summary:first-of-type,audio[controls],video[controls],[contenteditable]:not([contenteditable=false])';
  var HOV = new Set();
  (function () {
    function parts(sel) { // compounds with the combinator before each, at top level
      var out = [], cur = '', dep = 0, comb = '';
      for (var a = 0; a < sel.length; a++) {
        var ch = sel[a];
        if (ch === '(' || ch === '[') dep++;
        else if (ch === ')' || ch === ']') dep--;
        if (!dep && /[\s>+~]/.test(ch)) { if (cur) { out.push({ c: cur, k: comb }); cur = ''; comb = ' '; } if (!/\s/.test(ch)) comb = ch; continue; }
        cur += ch;
      }
      if (cur) out.push({ c: cur, k: comb });
      return out;
    }
    function strip(c) { c = c.replace(/::[\w-]+(\([^)]*\))?/g, '').replace(/:(hover|active|before|after|first-line|first-letter)(?![\w-])/g, ''); return c || '*'; }
    function join(ps) { return ps.map(function (o, a) { return (a ? (o.k === ' ' ? ' ' : ' ' + o.k + ' ') : '') + strip(o.c); }).join(''); }
    function qsa(s) { try { return Array.from(D.querySelectorAll(s)); } catch (e2) { return []; } }
    function rel(e, s) { return e !== s && (e.contains(s) || (!!e.parentNode && e.parentNode.contains(s) && !!(e.compareDocumentPosition(s) & 4))); }
    function topSplit(t) { var out = [], cur = '', dep = 0; for (var a = 0; a < t.length; a++) { var ch = t[a]; if (ch === '(' || ch === '[') dep++; else if (ch === ')' || ch === ']') dep--; if (ch === ',' && !dep) { out.push(cur.trim()); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur.trim()); return out; }
    function walk(rules) {
      for (var a = 0; a < rules.length; a++) {
        var r = rules[a];
        try {
          if (typeof CSSMediaRule !== 'undefined' && r instanceof CSSMediaRule && !G.matchMedia(r.media.mediaText).matches) continue;
          if (typeof CSSSupportsRule !== 'undefined' && r instanceof CSSSupportsRule && !CSS.supports(r.conditionText)) continue;
          if (r.styleSheet) { walk(r.styleSheet.cssRules); continue; }
          if (r.selectorText && /:(hover|active)(?![\w-])/.test(r.selectorText)) topSplit(r.selectorText).forEach(function (sel) {
            var ps = parts(sel);
            var subj = null;
            ps.forEach(function (p, n) {
              if (!/:(hover|active)(?![\w-])/.test(p.c)) return;
              if (!subj) subj = qsa(join(ps));
              if (n === ps.length - 1) subj.forEach(function (e) { HOV.add(e); });
              else qsa(join(ps.slice(0, n + 1))).forEach(function (e) { if (subj.some(function (s) { return rel(e, s); })) HOV.add(e); });
            });
          });
          if (r.cssRules) walk(r.cssRules);
        } catch (e3) {}
      }
    }
    for (var a = 0; a < D.styleSheets.length; a++) { try { walk(D.styleSheets[a].cssRules); } catch (e4) {} }
  })();
  function responds(n) {
    if (n.nodeType === 9) return DOCR;
    if (n.nodeType !== 1) return false;
    if (n.matches(FOCUS) && n.tagName !== 'IFRAME') return true;
    if (n.tagName === 'LABEL' && n.control && !n.control.disabled) return true;
    if (n.matches(LISTEN)) return true;
    return HOV.has(n);
  }
  function up(n) { return n.parentNode && n.parentNode.nodeType === 11 && n.parentNode.host ? n.parentNode.host : n.parentNode; }

  // 5. CompileSubtargetList: candidates are nodes with a responder (self or ancestor); skip those whose responder is an
  // ancestor of another responder (the inner-most responder wins); each candidate's quads become subtargets.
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

  // 6. FindNodeWithLowestDistanceMetric with HybridDistanceFunction and SnapTo, on enclosing int rects (device px).
  var tw = tR - tL, th = tB - tT, rsq = 0.25 * (tw * tw + th * th);
  var best = null, bestS = Infinity, sx = 0, sy = 0, scored = dbg ? [] : null;
  subs.forEach(function (s) {
    var q = s.q, bl = Math.floor(q.l * Z), bt = Math.floor(q.t * Z), br = Math.ceil(q.r * Z), bb = Math.ceil(q.b * Z);
    var bw = br - bl, bh = bb - bt;
    var px = Math.min(Math.max(hx, bl), br), py = Math.min(Math.max(hy, bt), bb);
    var dist = ((px - hx) * (px - hx) + (py - hy) * (py - hy)) / rsq;
    var moa = Math.max(Math.min(tw, bw) * Math.min(th, bh), 1);
    var iw = Math.max(0, Math.min(br, tR) - Math.max(bl, tL)), ih = Math.max(0, Math.min(bb, tB) - Math.max(bt, tT));
    var score = (1 - (iw * ih) / moa) + dist;
    var snap = null;
    if (hx >= bl && hx < br && hy >= bt && hy < bb) snap = [hx, hy];
    else if (bw > 0 && bh > 0 && iw > 0 && ih > 0) { var il = Math.max(bl, tL), it = Math.max(bt, tT); snap = [il + Math.trunc(iw / 2), it + Math.trunc(ih / 2)]; }
    if (scored) scored.push([s.n, [bl, bt, br, bb], score, snap]);
    if (score < bestS) { if (snap) { best = s.n; bestS = score; sx = snap[0]; sy = snap[1]; } }
    else if (score - bestS < 1e-6) { if (snap && best && best !== s.n && best.contains(s.n)) { best = s.n; sx = snap[0]; sy = snap[1]; } }
  });
  // 7. The click's target: a point hit test at the adjusted point (or at the touch point when nothing was adjusted to).
  // Blink's point hit test (HitTestResultInFrame) answers inside the frame's rect only: a point the adjustment moved
  // below the fold gets no target and the tap no click. In the last half pixel at the right and bottom, where
  // elementFromPoint does not answer (it rounds the point first), take the last element in document order, hit-testable,
  // whose box or one of whose texts contains the point (normal flow: later paints on top).
  function pointHit(px, py) {
    if (!(px >= 0 && py >= 0 && px < VW && py < VH)) return null; // outside the frame: Blink finds nothing, no click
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
  // (no candidate: the tap's click is hit-tested at the tap point FLOORED to whole device px, as
  // GestureManager::HandleGestureTap does with gfx::ToFlooredPoint; the adjusted point is whole device px already)
  var res = best ? pointHit(sx / Z, sy / Z) : pointHit(Math.floor(fr(fr(ux) * Z)) / Z, Math.floor(fr(fr(uy) * Z)) / Z);
  if (dbg) { dbg.C = C; dbg.nodes = nodes; dbg.cands = cands; dbg.scored = scored; dbg.best = best; dbg.snap = best ? [sx / Z, sy / Z] : null; dbg.res = res; dbg.docr = DOCR; G.__adjLast = dbg; }
  return res;
}
