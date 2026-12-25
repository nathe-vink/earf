// the page's own ta() (M10b, inlined at the end of the body) as adjG: element, or null when it gives no click
function adjG(x, y, w, h) { var r = ta(x, y, w, h); if (r === null) throw new Error('ta() declined (zoom)'); return r ? r[0] : null; }
