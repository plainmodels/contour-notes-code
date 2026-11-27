/* cn02 scenes (loaded after contour/engine/engine.js). Canada and Siberia need a conic map, many rings, a border line
   and a buffer drawn along it, so they get their own map scene here. All geometry comes from EP.data (data.json). */
"use strict";
const CN2 = {
  sets: {
    ca: { lcc: [49, 77, -95, 63], land: "land", nb: "neighbours", outline: "outline_rings", border: "border_south", border2: "border_alaska", cities: "cities", hemi: -1 },
    ru: { lcc: [50, 70, 105, 60], land: "ru_land_layer", nb: "ru_neighbours", outline: "ru_outline", border: "ru_border", cities: "ru_cities", hemi: 1 },
  },
  names: { "Québec": "Québec City", "Montréal": "Montréal", "St.  Petersburg": "St Petersburg", "St. John's": "St John's" },
};
/* Lambert conformal conic on a unit sphere: lcc = [phi1, phi2, lon0, lat0] in degrees */
function cn02LCC(lcc) {
  const r = Math.PI / 180, p1 = lcc[0] * r, p2 = lcc[1] * r, l0 = lcc[2] * r, f0 = lcc[3] * r;
  const n = Math.log(Math.cos(p1) / Math.cos(p2)) / Math.log(Math.tan(Math.PI / 4 + p2 / 2) / Math.tan(Math.PI / 4 + p1 / 2));
  const F = Math.cos(p1) * Math.pow(Math.tan(Math.PI / 4 + p1 / 2), n) / n, rho0 = F / Math.pow(Math.tan(Math.PI / 4 + f0 / 2), n);
  return (lon, lat) => { const rho = F / Math.pow(Math.tan(Math.PI / 4 + lat * r / 2), n), th = n * (lon * r - l0); return [rho * Math.sin(th), rho0 - rho * Math.cos(th)]; };
}
function cn02Proj(set, view, box, pts) {
  const f = cn02LCC(CN2.sets[set].lcc); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  if (pts) pts.forEach(([a, b]) => { const [x, y] = f(a, b); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); });
  else for (let i = 0; i <= 20; i++) { const u = view[0] + (view[2] - view[0]) * i / 20, v = view[1] + (view[3] - view[1]) * i / 20;
    [[u, view[1]], [u, view[3]], [view[0], v], [view[2], v]].forEach(([a, b]) => { const [x, y] = f(a, b); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }); }
  const s = Math.min(box[2] / (x1 - x0), box[3] / (y1 - y0)), cx = box[0] + box[2] / 2, cy = box[1] + box[3] / 2, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
  const P = (lon, lat) => { const [x, y] = f(lon, lat); return [cx + (x - mx) * s, cy - (y - my) * s]; };
  P.pxPerKm = s / 6371.0; P.s = s; return P;
}
function cn02Ring(P, ring) { ring.forEach(([x, y], i) => { const [a, b] = P(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); }); ctx.closePath(); }
function cn02Label(s, x, y, o) { ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8; text(s, x, y, o); ctx.restore(); }

S.cn02_map = (t, d, p) => {
  const set = p.set || "ca", SS = CN2.sets[set], D = EP.data, box = p.box || [140, 130, 1640, 860];
  const z = p.view2 ? ease(prog(t, d * (p.zfrom || 0.1), d * (p.zto || 0.6))) : 0, view = p.view2 ? lerpView(p.view, p.view2, z) : p.view;
  if (p.fit && !CN2["fit_" + set]) CN2["fit_" + set] = D[SS.outline].flatMap((r) => r.filter((q, i) => i % 6 === 0));
  const P = cn02Proj(set, view, box, p.fitPts || (p.fit ? CN2["fit_" + set] : null));
  const ok = (r) => SS.hemi < 0 ? r.every((q) => q[0] < 0) : r.every((q) => q[0] > -30);
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip(); rect(box[0], box[1], box[2], box[3], "#101a30", 0);
  D[SS.land].forEach((r) => { if (ok(r)) { ctx.beginPath(); cn02Ring(P, r); ctx.fillStyle = "#1c2a48"; ctx.fill(); } });
  D[SS.nb].forEach((n) => n.rings.forEach((r) => { if (ok(r)) { ctx.beginPath(); cn02Ring(P, r); ctx.strokeStyle = "rgba(169,179,199,0.35)"; ctx.lineWidth = 1.5; ctx.stroke(); } }));
  ctx.beginPath(); D[SS.outline].forEach((r) => cn02Ring(P, r)); ctx.fillStyle = C.landHi; ctx.fill(); ctx.strokeStyle = "rgba(232,193,112,0.55)"; ctx.lineWidth = 1.5; ctx.stroke();
  (p.lats || []).forEach((L, i) => { const a = fadeIn(t, d * (L.at || 0.2), 0.6); ctx.globalAlpha = a; ctx.setLineDash([12, 10]); ctx.strokeStyle = L.col || C.ink; ctx.lineWidth = 2.5; ctx.beginPath();
    for (let k = 0; k <= 120; k++) { const lo = view[0] - 10 + (view[2] - view[0] + 20) * k / 120, [x, y] = P(lo, L.lat); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.setLineDash([]);
    if (L.fill) { ctx.beginPath(); D[SS.outline].forEach((r) => cn02Ring(P, r)); ctx.save(); ctx.clip(); ctx.beginPath();
      for (let k = 0; k <= 120; k++) { const lo = view[0] - 10 + (view[2] - view[0] + 20) * k / 120, [x, y] = P(lo, L.lat); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      const [ex, ey] = P(view[2] + 10, view[1] - 15), [sx, sy] = P(view[0] - 10, view[1] - 15); ctx.lineTo(ex, ey); ctx.lineTo(sx, sy); ctx.closePath(); ctx.fillStyle = L.fill; ctx.globalAlpha = 0.6 * a; ctx.fill(); ctx.restore(); }
    ctx.globalAlpha = a; const [lx, ly] = P(L.labelLon !== undefined ? L.labelLon : view[0] + 2, L.lat); cn02Label(L.label, lx, ly - 12, { px: 26, weight: 700, color: L.col || C.ink, align: L.align || "left" }); });
  ctx.globalAlpha = 1;
  if (p.band) {             // everything within `band` km of the border, clipped to the country's outline
    const g = fadeIn(t, d * (p.bandAt || 0.2), 1.0), km = p.bandGrow ? lerp(p.bandGrow[0], p.band, ease(prog(t, d * p.bandGrow[1], d * p.bandGrow[2]))) : p.band;
    ctx.save(); ctx.beginPath(); D[SS.outline].forEach((r) => cn02Ring(P, r)); ctx.clip(); ctx.globalAlpha = 0.7 * g;
    const lines = D[SS.border].concat(p.alaska ? D[SS.border2] || [] : []); lines.forEach((s) => pline(P, s, C.green, Math.max(2, 2 * km * P.pxPerKm)));
    ctx.restore(); ctx.globalAlpha = 1;
    if (p.bandLabel) { ctx.globalAlpha = g; const [bx, by] = P(p.bandLabel[0], p.bandLabel[1]); cn02Label(p.bandLabel[2].replace("{km}", Math.round(km)), bx, by, { px: 30, weight: 700, color: C.green }); ctx.globalAlpha = 1; }
  }
  if (p.border !== false) { const g = p.draw ? ease(prog(t, d * p.draw[0], d * p.draw[1])) : 1;
    D[SS.border].forEach((s) => pline(P, s, C.gold, p.thin ? 3 : 4.5, g)); if (p.alaska && D[SS.border2]) D[SS.border2].forEach((s) => { ctx.setLineDash([8, 8]); pline(P, s, C.gold, 3, g); ctx.setLineDash([]); }); }
  if (p.cities) {
    const list = D[SS.cities].filter((c) => c.pop_max >= (p.minPop || 0)), cg = fadeIn(t, d * (p.citiesAt || 0.3), 0.8);
    const rad = (c) => Math.max(3.5, Math.sqrt(c.pop_max) * (p.rk || 0.011) * Math.sqrt(P.pxPerKm / 0.33));
    list.forEach((c, i) => { const [x, y] = P(c.lon, c.lat), r = rad(c), near = c.dist_km <= (p.nearKm || 160);
      ctx.globalAlpha = cg * fadeIn(t, d * (p.citiesAt || 0.3) + Math.min(i, 120) * 0.02, 0.4); ctx.beginPath(); ctx.arc(x, y, r, 0, 7);
      ctx.fillStyle = p.colourNear ? (near ? "rgba(232,193,112,0.88)" : "rgba(232,119,90,0.88)") : "rgba(232,193,112,0.88)"; ctx.fill(); ctx.strokeStyle = C.bg; ctx.lineWidth = 1.5; ctx.stroke(); });
    (p.labels || []).forEach((nm, i) => { const c = D[SS.cities].find((q) => q.name === nm); if (!c) return; const [x, y] = P(c.lon, c.lat);
      ctx.globalAlpha = fadeIn(t, d * (p.labelsAt || 0.45) + i * 0.12, 0.4); const left = (p.labelLeft || []).includes(nm), up = (p.labelUp || []).includes(nm), dn = (p.labelDown || []).includes(nm);
      const off = rad(c) + 10, txt = (CN2.names[nm] || nm) + (p.labelKm ? ` · ${Math.round(c.dist_km)} km` : "");
      cn02Label(txt, x + (left ? -off : off), y + (up ? -off : dn ? off + 22 : 10), { px: p.labelPx || 28, weight: 700, align: left ? "right" : "left" }); });
    ctx.globalAlpha = 1;
  }
  ctx.restore();
  if (p.scaleKm) { const km = p.scaleKm, L = km * P.pxPerKm, x = box[0] + 40, y = box[1] + box[3] - 40;
    ctx.fillStyle = C.ink; ctx.fillRect(x, y, L, 4); ctx.fillRect(x, y - 10, 3, 14); ctx.fillRect(x + L - 3, y - 10, 3, 14); text(km + " km", x + L / 2, y - 16, { px: 24, align: "center" }); }
  if (p.head) text(p.head, box[0], box[1] - 24, { px: 28, color: C.dim });
  if (p.note) { ctx.globalAlpha = fadeIn(t, d * (p.noteAt || 0.5), 0.6); const lines = p.note, nh = 50 + lines.length * 52, nw = p.noteW || 640;
    let ny = p.notePos === "br" || p.notePos === "bl" ? box[1] + box[3] - 30 - nh : box[1] + 30, nx = p.notePos === "bl" || p.notePos === "tl" ? box[0] + 30 : box[0] + box[2] - nw - 30;
    if (p.noteXY) { nx = p.noteXY[0]; ny = p.noteXY[1]; }
    rect(nx, ny, nw, nh, "rgba(20,32,58,0.92)", 4, C.gold, 2);
    lines.forEach((l, i) => text(l, nx + 30, ny + 62 + i * 52, { px: i === 0 ? 40 : 30, serif: i === 0, color: i === 0 ? C.gold : C.ink })); ctx.globalAlpha = 1; }
  if (p.legend) { const ly = box[1] + box[3] + 22; p.legend.forEach((l, i) => { ctx.globalAlpha = fadeIn(t, d * 0.4, 0.5); rect(box[0] + 10 + i * 660, ly, 28, 28, l.col, 14); text(l.txt, box[0] + 50 + i * 660, ly + 24, { px: 28 }); }); ctx.globalAlpha = 1; }
};

/* monthly mean temperature lines for a few cities (WMO normals, mean of daily high and low), with a 10 degree mark */
S.cn02_temps = (t, d, p) => {
  const CL = EP.data.climate.filter((c) => p.cities.includes(c.name)), x0 = 300, y0 = 230, w = 1160, h = 640, lo = -32, hi = 26;
  const X = (i) => x0 + (i + 0.5) * w / 12, Y = (v) => y0 + (hi - v) / (hi - lo) * h;
  text(p.head, 200, 190, { px: 30, color: C.dim });
  ctx.fillStyle = C.line; [-30, -20, -10, 0, 10, 20].forEach((v) => { ctx.fillRect(x0, Y(v), w, 1); text(v + "°C", x0 - 16, Y(v) + 9, { px: 22, color: C.dim, align: "right" }); });
  "JFMAMJJASOND".split("").forEach((m, i) => text(m, X(i), y0 + h + 40, { px: 26, color: C.dim, align: "center" }));
  ctx.globalAlpha = fadeIn(t, d * 0.08, 0.6); ctx.setLineDash([14, 10]); ctx.strokeStyle = C.gold; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x0, Y(10)); ctx.lineTo(x0 + w, Y(10)); ctx.stroke(); ctx.setLineDash([]);
  text("10°C", x0 + w + 16, Y(10) + 9, { px: 26, weight: 700, color: C.gold }); ctx.fillStyle = C.ink; ctx.fillRect(x0, Y(0), w, 2); ctx.globalAlpha = 1;
  const cols = p.cols || {}; const ly = []; CL.forEach((c, k) => { const s = d * (0.12 + k * (p.step || 0.1)), g = ease(prog(t, s, s + 1.2)); ctx.globalAlpha = fadeIn(t, s, 0.3);
    const n = Math.max(1, Math.round(g * 11)); ctx.strokeStyle = cols[c.name] || C.ink; ctx.lineWidth = 5; ctx.lineJoin = "round"; ctx.beginPath();
    for (let i = 0; i <= n; i++) { const [a, b] = [X(i), Y(c.mean[i])]; i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); } ctx.stroke();
    if (g > 0.95) { let yy = Y(c.mean[11]) + 9; ly.forEach((q) => { if (Math.abs(q - yy) < 34) yy = q + 34; }); ly.push(yy); text(c.name, x0 + w + 16, yy, { px: 28, weight: 700, color: cols[c.name] || C.ink }); } });
  ctx.globalAlpha = 1; if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.7, 0.5); text(p.foot, 200, y0 + h + 100, { px: 28, color: C.dim }); ctx.globalAlpha = 1; }
};

/* two cumulative curves on one chart: [{key, col, label}], xmax km */
S.cn02_curves = (t, d, p) => {
  const x0 = 260, y0 = 860, w = 1400, h = 560, xm = p.xmax || 1000, X = (v) => x0 + (Math.min(v, xm) / xm) * w, Y = (v) => y0 - v * h;
  text(p.head, x0, 200, { px: 30, color: C.dim });
  ctx.fillStyle = C.line; [0.25, 0.5, 0.75, 1].forEach((v) => { ctx.fillRect(x0, Y(v), w, 1); text(Math.round(v * 100) + "%", x0 - 16, Y(v) + 9, { px: 24, color: C.dim, align: "right" }); });
  for (let v = 0; v <= xm; v += (p.xstep || 100)) text(v + " km", X(v), y0 + 40, { px: 24, color: C.dim, align: "center" });
  ctx.fillStyle = C.ink; ctx.fillRect(x0, y0, w, 2);
  (p.vlines || []).forEach(([x, s]) => { ctx.globalAlpha = fadeIn(t, d * 0.6, 0.5); ctx.setLineDash([8, 8]); ctx.strokeStyle = C.dim; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(x), Y(0)); ctx.lineTo(X(x), Y(1.02)); ctx.stroke(); ctx.setLineDash([]); text(s, X(x) + 8, Y(1.02) + 4, { px: 24, color: C.dim }); ctx.globalAlpha = 1; });
  p.series.forEach((S0, k) => { const pts = EP.data[S0.key], s = d * (0.05 + k * 0.25), g = ease(prog(t, s, s + d * 0.4)), xg = xm * g;
    ctx.globalAlpha = fadeIn(t, s, 0.3); ctx.strokeStyle = S0.col; ctx.lineWidth = 6; ctx.lineJoin = "round"; ctx.beginPath(); ctx.moveTo(X(0), Y(0)); let last = 0;
    pts.forEach(([x, v]) => { if (x > xg) return; ctx.lineTo(X(x), Y(last)); ctx.lineTo(X(x), Y(v)); last = v; }); ctx.lineTo(X(xg), Y(last)); ctx.stroke();
    if (g > 0.98) { const hx = pts.find((q) => q[1] >= 0.5)[0]; ctx.fillStyle = S0.col; ctx.beginPath(); ctx.arc(X(hx), Y(0.5), 10, 0, 7); ctx.fill();
      text(S0.half.replace("{km}", Math.round(hx)), X(hx) + 18, Y(0.5) + (k ? 44 : -18), { px: 30, weight: 700, color: S0.col }); }
    rect(x0 + w - 760 + k * 340, 250, 34, 34, S0.col, 3); text(S0.label, x0 + w - 710 + k * 340, 278, { px: 30 }); ctx.globalAlpha = 1; });
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.75, 0.5); text(p.foot, x0, y0 + 100, { px: 28, color: C.dim }); ctx.globalAlpha = 1; }
};

/* end card: same layout as the engine's, without promising a code link */
S.cn02_endcard = (t, d, p) => {
  text("Contour Notes", 150, 300, { px: 108, serif: true }); underline(154, 334, measure("Contour Notes", 108, true), C.gold, ease(prog(t, 0.3, 1.3)));
  text("Why places are the way they are, drawn from the data.", 154, 400, { px: 38, color: C.gold });
  text(p.next_label || "Next", 154, 560, { px: 30, color: C.dim });
  (p.next || []).forEach((l, i) => text(l, 154, 628 + i * 66, { px: 52, serif: true }));
  text("Sources, and how it was made, are in the description.", 154, 900, { px: 30, color: C.dim });
  ctx.setLineDash([10, 10]); rect(1220, 170, 560, 315, null, 6, C.faint, 3); ctx.beginPath(); ctx.arc(1500, 790, 170, 0, 7); ctx.strokeStyle = C.faint; ctx.stroke(); ctx.setLineDash([]);
};
