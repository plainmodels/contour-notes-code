/* cn04 scenes (Russia's coast). Loaded after contour/engine/engine.js; uses its helpers (ctx, C, text, rect, line, fadeIn,
   ease, prog, lerp, measure, sheet, underline). Longitudes in EP.data are unwrapped to 0-360 east, so Chukotka (east of 180)
   sits at 180-191 and nothing is split at the date line. Maps use an Albers equal-area conic (standard parallels 50 and 70 N,
   central meridian 100 E), the usual way to draw Russia without stretching the north. */
"use strict";
const CN4 = { phi1: 50, phi2: 70, phi0: 60, lam0: 100, R: 6371.0088,
  grp: { Arctic: "#d4e6f1", Pacific: "#6fb7d6", Baltic: "#e8c170", "Black Sea": "#e8c170", Caspian: "#7d8aa6" } };
(function () { const r = Math.PI / 180, s1 = Math.sin(CN4.phi1 * r), s2 = Math.sin(CN4.phi2 * r);
  CN4.n = (s1 + s2) / 2; CN4.Cc = Math.cos(CN4.phi1 * r) ** 2 + 2 * CN4.n * s1; CN4.rho0 = Math.sqrt(CN4.Cc - 2 * CN4.n * Math.sin(CN4.phi0 * r)) / CN4.n; })();
function cn04_xy(lon, lat) {          // km on the conic
  const r = Math.PI / 180, rho = Math.sqrt(CN4.Cc - 2 * CN4.n * Math.sin(lat * r)) / CN4.n, th = CN4.n * (lon - CN4.lam0) * r;
  return [rho * Math.sin(th) * CN4.R, (CN4.rho0 - rho * Math.cos(th)) * CN4.R];
}
function cn04_proj(view, box) {       // view = {c: [lon, lat], w: km across the box}
  const [cx, cy] = cn04_xy(view.c[0], view.c[1]), s = box[2] / view.w, ox = box[0] + box[2] / 2, oy = box[1] + box[3] / 2;
  const th = CN4.n * (view.c[0] - CN4.lam0) * Math.PI / 180, co = Math.cos(th), si = Math.sin(th);   // turn so the centre meridian points up
  const P = (lon, lat) => { const [x, y] = cn04_xy(lon, lat), dx = x - cx, dy = y - cy; return [ox + (dx * co + dy * si) * s, oy - (-dx * si + dy * co) * s]; };
  P.pxPerKm = s; P.s = s; return P;
}
function cn04_lerpView(a, b, x) { return { c: [lerp(a.c[0], b.c[0], x), lerp(a.c[1], b.c[1], x)], w: Math.exp(lerp(Math.log(a.w), Math.log(b.w), x)) }; }
function cn04_path(P, pts, close) { ctx.beginPath(); pts.forEach(([x, y], i) => { const [a, b] = P(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); }); if (close) ctx.closePath(); }
function cn04_poly(P, ring, fill, stroke, lw) { cn04_path(P, ring, true); if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 2; ctx.lineJoin = "round"; ctx.stroke(); } }
function cn04_line(P, pts, col, lw, dash) { if (pts.length < 2) return; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = "round"; ctx.lineCap = "round";
  ctx.setLineDash(dash || []); cn04_path(P, pts, false); ctx.stroke(); ctx.setLineDash([]); }
function cn04_label(s, x, y, o) { ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 9; text(s, x, y, o); ctx.restore(); }
function cn04_runs(pts, test) {       // split a polyline into runs where test(midpoint) is constant
  const out = []; let cur = [pts[0]], st = null;
  for (let i = 0; i < pts.length - 1; i++) { const m = test((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2);
    if (st === null) st = m; if (m !== st) { out.push([cur, st]); cur = [pts[i]]; st = m; } cur.push(pts[i + 1]); }
  out.push([cur, st]); return out;
}
function cn04_distCol(d) {            // distance to the sea: near = pale, far = deep red-brown
  const stops = [[0, [143, 209, 158]], [250, [201, 168, 106]], [750, [196, 120, 78]], [1500, [140, 62, 52]], [2300, [90, 34, 40]]];
  for (let i = 1; i < stops.length; i++) if (d <= stops[i][0]) { const [a, ca] = stops[i - 1], [b, cb] = stops[i], f = (d - a) / (b - a);
    return `rgb(${ca.map((v, k) => Math.round(v + (cb[k] - v) * f)).join(",")})`; }
  return "rgb(90,34,40)";
}
const CN4_RU = { c: [92, 66.5], w: 9300 };

S.cn04_map = (t, d, p) => {
  const D = EP.data, box = p.box || [140, 130, 1640, 860], z = p.view2 ? ease(prog(t, d * (p.zfrom || 0.1), d * (p.zto || 0.6))) : 0;
  const view = p.view2 ? cn04_lerpView(p.view || CN4_RU, p.view2, z) : (p.view || CN4_RU), P = cn04_proj(view, box);
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip();
  rect(box[0], box[1], box[2], box[3], "#101a30", 0);
  if (p.graticule !== false) { ctx.strokeStyle = "rgba(232,193,112,0.10)"; ctx.lineWidth = 1;
    for (let la = 40; la <= 80; la += 10) { const pts = []; for (let lo = 0; lo <= 220; lo += 2) pts.push([lo, la]); cn04_path(P, pts); ctx.stroke(); }
    for (let lo = 20; lo <= 200; lo += 20) { const pts = []; for (let la = 35; la <= 88; la += 1) pts.push([lo, la]); cn04_path(P, pts); ctx.stroke(); } }
  D.land.forEach((r) => cn04_poly(P, r, C.land, null));
  D.neighbours.forEach((n) => n.rings.forEach((r) => cn04_poly(P, r, null, "rgba(169,179,199,0.30)", 1.2)));
  cn04_poly(P, D.crimea, null, "rgba(169,179,199,0.30)", 1.2);
  const ru = p.dim ? "#2b3f66" : C.landHi;
  D.rings.forEach((r) => cn04_poly(P, r, ru, null));
  if (p.raster) { const g = fadeIn(t, d * (p.rasterAt || 0.1), 1.0), Rr = D.dist_raster; ctx.globalAlpha = 0.92 * g;
    Rr.rows.forEach((row, i) => row.forEach((v, j) => { if (v === null) return; const lo = Rr.lon0 + j * Rr.dlon, la = Rr.lat0 + i * Rr.dlat;
      cn04_poly(P, [[lo, la], [lo + Rr.dlon, la], [lo + Rr.dlon, la + Rr.dlat], [lo, la + Rr.dlat]], cn04_distCol(v), cn04_distCol(v), 0.8); }));
    ctx.globalAlpha = 1; }
  if (p.circle) { const g = fadeIn(t, d * (p.circleAt || 0.2), 0.8), pts = []; for (let lo = 14; lo <= 196; lo += 1) pts.push([lo, D.arctic_circle]);
    ctx.globalAlpha = g; cn04_line(P, pts, C.gold, 3, [14, 10]);
    if (p.circleLabel !== false) { const [x, y] = P(p.circleLabelLon || 52, D.arctic_circle); cn04_label("Arctic Circle", x, y - 14, { px: 26, weight: 700, color: C.gold, align: "center" }); }
    ctx.globalAlpha = 1; }
  // outline of Russia's land on top of fills
  D.rings.forEach((r) => cn04_poly(P, r, null, "rgba(232,193,112,0.45)", 1.0));
  if (p.coast) {          // "plain" | "group" | "arctic"
    const cg = p.coastDraw ? ease(prog(t, d * p.coastDraw[0], d * p.coastDraw[1])) : 1, upto = cg * D.pieces_total, lw = p.coastW || 3.2;
    ctx.globalAlpha = p.coastAlpha || 1;
    D.pieces.forEach((pc) => { if (pc.o > upto) return; let pts = pc.pts;
      if (pc.o + pc.L > upto) { const n = Math.max(2, Math.floor(((upto - pc.o) / pc.L) * pts.length)); pts = pts.slice(0, n); }
      if (p.coast === "arctic") { if (!pc._ar) pc._ar = cn04_runs(pc.pts, (x, y) => y >= D.arctic_circle);
        let used = 0; pc._ar.forEach(([run, north]) => { const k = Math.min(run.length, pts.length - used); if (k >= 2) cn04_line(P, run.slice(0, k), north ? C.red : (pc.g === "Caspian" ? CN4.grp.Caspian : C.river), lw); used += run.length - 1; }); }
      else cn04_line(P, pts, p.coast === "group" ? CN4.grp[pc.g] : C.gold, p.coast === "group" && (pc.g === "Baltic" || pc.g === "Black Sea") ? lw * 2 : lw); });
    ctx.globalAlpha = 1; }
  if (p.near) { const g = fadeIn(t, d * (p.nearAt || 0.3), 0.8); ctx.globalAlpha = 0.9 * g;
    D.near_lines.forEach((s) => cn04_line(P, s, C.green, Math.max(p.nearMin || 7, 2 * (p.near === true ? 50 : p.near) * P.pxPerKm))); ctx.globalAlpha = 1; }
  if (p.walk) { const g1 = fadeIn(t, d * (p.walkAt0 || 0.05), 0.6);
    ctx.globalAlpha = g1; D.kola_lines.forEach((s) => cn04_line(P, s, C.gold, 3));
    (p.walk || []).forEach((w, k) => { const ga = fadeIn(t, d * w.at, 0.6), gd = ease(prog(t, d * w.at, d * (w.at + (w.dur || 0.25)))); ctx.globalAlpha = ga;
      D.kola_walk[String(w.r)].forEach((s) => { const n = Math.max(2, Math.ceil(gd * s.length)), q = s.slice(0, n); cn04_line(P, q, w.col, 3);
        q.forEach(([x, y]) => { const [a, b] = P(x, y); ctx.beginPath(); ctx.arc(a, b, 4.5, 0, 7); ctx.fillStyle = w.col; ctx.fill(); }); }); });
    ctx.globalAlpha = 1; }
  if (p.cities) { const cg = fadeIn(t, d * (p.citiesAt || 0.3), 0.8), list = D.cities.filter((c) => c.pop_max >= (p.minPop || 0));
    const rad = (c) => Math.max(3.5, Math.sqrt(c.pop_max) * (p.rk || 0.010) * Math.sqrt(P.s / 0.2));
    list.forEach((c) => { const [x, y] = P(c.lon, c.lat); let col = "rgba(232,193,112,0.85)";
      if (p.colourBy === "sea") col = c.sea_km <= (p.nearKm || 50) ? "rgba(143,209,158,0.92)" : "rgba(232,193,112,0.85)";
      if (p.colourBy === "group") col = c.group === "Pacific" ? "rgba(111,183,214,0.92)" : c.group === "Arctic" ? "rgba(212,230,241,0.92)" : "rgba(232,193,112,0.9)";
      ctx.globalAlpha = cg; ctx.beginPath(); ctx.arc(x, y, rad(c), 0, 7); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = C.bg; ctx.lineWidth = 1.5; ctx.stroke(); });
    ctx.globalAlpha = 1;
    (p.labels || []).forEach((nm, i) => { const c = D.cities.find((q) => q.name === nm); if (!c) return; const [x, y] = P(c.lon, c.lat), left = (p.labelLeft || []).includes(nm);
      ctx.globalAlpha = fadeIn(t, d * (p.labelsAt || 0.45) + i * 0.15, 0.4); const off = rad(c) + 10;
      cn04_label(c.label, x + (left ? -off : off), y + 10, { px: p.labelPx || 28, weight: 700, align: left ? "right" : "left" }); });
    ctx.globalAlpha = 1; }
  if (p.ports) { p.ports.forEach((nm, i) => { const q = D.ports.find((r) => r.name === nm); if (!q) return; const [x, y] = P(q.lon, q.lat), a = fadeIn(t, d * (p.portsAt || 0.2) + i * (p.portStep || 0.5), 0.4);
      const col = p.portColour === false ? C.gold : (q.open ? C.green : C.red), left = (p.portLeft || []).includes(nm), dy = (p.portDy || {})[nm] || 0; ctx.globalAlpha = a;
      ctx.beginPath(); ctx.arc(x, y, 11, 0, 7); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = C.bg; ctx.lineWidth = 3; ctx.stroke();
      cn04_label(q.label, x + (left ? -20 : 20), y + 10 + dy, { px: 30, weight: 700, color: col, align: left ? "right" : "left" });
      if (p.portLat) cn04_label(q.lat.toFixed(0) + "° N", x + (left ? -20 : 20), y + 44 + dy, { px: 24, color: C.ink, align: left ? "right" : "left" }); });
    ctx.globalAlpha = 1; }
  if (p.mark) { const [x, y] = P(p.mark.lon, p.mark.lat), a = fadeIn(t, d * (p.mark.at || 0.4), 0.5); ctx.globalAlpha = a;
    ctx.strokeStyle = C.red; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x - 14, y - 14); ctx.lineTo(x + 14, y + 14); ctx.moveTo(x + 14, y - 14); ctx.lineTo(x - 14, y + 14); ctx.stroke();
    cn04_label(p.mark.txt, x + 24, y + 10, { px: 28, weight: 700, color: C.red }); ctx.globalAlpha = 1; }
  ctx.restore();
  if (p.scaleKm) { const km = p.scaleKm, L = km * P.pxPerKm, x = box[0] + 40, y = box[1] + box[3] - 40;
    ctx.fillStyle = C.ink; ctx.fillRect(x, y, L, 4); ctx.fillRect(x, y - 10, 3, 14); ctx.fillRect(x + L - 3, y - 10, 3, 14); text(km.toLocaleString("en-US") + " km", x + L / 2, y - 16, { px: 24, align: "center" }); }
  if (p.head) text(p.head, box[0], box[1] - 24, { px: 28, color: C.dim });
  if (p.note) { ctx.globalAlpha = fadeIn(t, d * (p.noteAt || 0.5), 0.6); const lines = p.note, nh = 50 + lines.length * 52, nw = p.noteW || 590;
    let nx = p.notePos === "bl" || p.notePos === "tl" ? box[0] + 30 : box[0] + box[2] - 30 - nw, ny = p.notePos === "br" || p.notePos === "bl" ? box[1] + box[3] - 30 - nh : box[1] + 30;
    if (p.noteXY) { nx = p.noteXY[0]; ny = p.noteXY[1]; }
    rect(nx, ny, nw, nh, "rgba(20,32,58,0.92)", 4, C.gold, 2);
    lines.forEach((l, i) => text(l, nx + 30, ny + 62 + i * 52, { px: i === 0 ? 40 : 30, serif: i === 0, color: i === 0 ? C.gold : C.ink })); ctx.globalAlpha = 1; }
  if (p.legend) { const ly = box[1] + box[3] + 22, step = p.legendStep || 430; p.legend.forEach((l, i) => { ctx.globalAlpha = fadeIn(t, d * (p.legendAt || 0.4), 0.5);
      rect(box[0] + 10 + i * step, ly, 28, 28, l.col, 14); text(l.txt, box[0] + 50 + i * step, ly + 24, { px: 28 }); }); ctx.globalAlpha = 1; }
  if (p.rampLegend) { const x0 = box[0] + box[2] - 560, ly = box[1] + box[3] + 22; ctx.globalAlpha = fadeIn(t, d * 0.3, 0.5);
    for (let i = 0; i < 400; i++) { ctx.fillStyle = cn04_distCol(i / 400 * 2300); ctx.fillRect(x0 + i, ly, 1.5, 26); }
    text("at the coast", x0 - 14, ly + 22, { px: 24, align: "right" }); text("2,300 km from the sea", x0 + 414, ly + 22, { px: 24 }); ctx.globalAlpha = 1; }
};

/* coast length per degree of latitude: vertical bars, Arctic Circle marked, ports' latitudes as ticks */
S.cn04_latbars = (t, d, p) => {
  const L = EP.data.by_lat_km, x0 = 220, y0 = 800, w = 1480, h = 470, lat0 = 41, lat1 = 82, bw = w / (lat1 - lat0), mx = p.max || 3600;
  const X = (la) => x0 + (la - lat0) * bw;
  text(p.head, x0, 200, { px: 30, color: C.dim });
  ctx.fillStyle = C.line; [1000, 2000, 3000].forEach((v) => { ctx.fillRect(x0, y0 - (v / mx) * h, w, 1); text(v.toLocaleString("en-US") + " km", x0 - 14, y0 - (v / mx) * h + 8, { px: 22, color: C.dim, align: "right" }); });
  for (let la = lat0; la < lat1; la++) { const v = L[String(la)] || 0, s = d * (0.05 + (la - lat0) / (lat1 - lat0) * 0.45), g = ease(prog(t, s, s + 0.6)), bh = (v / mx) * h * g;
    rect(X(la) + 3, y0 - bh, bw - 6, bh, la + 0.5 >= EP.data.arctic_circle ? C.red : C.river, 2); }
  ctx.fillStyle = C.ink; ctx.fillRect(x0, y0, w, 2);
  for (let la = 45; la <= 80; la += 5) text(la + "° N", X(la), y0 + 38, { px: 24, color: C.dim, align: "center" });
  const ga = fadeIn(t, d * 0.45, 0.6); ctx.globalAlpha = ga; ctx.strokeStyle = C.gold; ctx.lineWidth = 3; ctx.setLineDash([12, 9]); ctx.beginPath();
  ctx.moveTo(X(EP.data.arctic_circle), y0 + 6); ctx.lineTo(X(EP.data.arctic_circle), y0 - h - 30); ctx.stroke(); ctx.setLineDash([]);
  text("Arctic Circle", X(EP.data.arctic_circle) - 12, y0 - h - 40, { px: 26, weight: 700, color: C.gold, align: "right" });
  text(p.big || "", X(EP.data.arctic_circle) + 20, y0 - h - 34, { px: 50, serif: true, color: C.red }); ctx.globalAlpha = 1;
  (p.ticks || []).forEach(([nm, la], i) => { const a = fadeIn(t, d * (0.6 + i * 0.05), 0.4); ctx.globalAlpha = a; ctx.fillStyle = C.gold; ctx.fillRect(X(la) - 1.5, y0 + 50, 3, 22);
    text(nm, X(la), y0 + 100 + (i % 2) * 34, { px: 24, weight: 700, align: "center" }); });
  ctx.globalAlpha = 1; if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.75, 0.5); text(p.foot, x0, 1000, { px: 26, color: C.dim }); ctx.globalAlpha = 1; }
};

S.cn04_endcard = (t, d, p) => {
  text("Contour Notes", 150, 300, { px: 108, serif: true }); underline(154, 334, measure("Contour Notes", 108, true), C.gold, ease(prog(t, 0.3, 1.3)));
  text("Why places are the way they are, drawn from the data.", 154, 400, { px: 38, color: C.gold });
  text(p.next_label || "Next", 154, 560, { px: 30, color: C.dim });
  (p.next || []).forEach((l, i) => text(l, 154, 628 + i * 66, { px: 52, serif: true }));
  text("Sources, and how this was made, are in the description.", 154, 900, { px: 30, color: C.dim });
  ctx.setLineDash([10, 10]); rect(1220, 170, 560, 315, null, 6, C.faint, 3); ctx.beginPath(); ctx.arc(1500, 790, 170, 0, 7); ctx.strokeStyle = C.faint; ctx.stroke(); ctx.setLineDash([]);
};
