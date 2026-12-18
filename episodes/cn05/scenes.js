/* cn05 (Chile) scenes, loaded after contour/engine/engine.js. Chile is 4,271 km tall and about 170 km wide, so a north-up map
   on a 1920x1080 screen would be a sliver. These scenes use their own projection: a local sinusoidal grid (true east-west
   distances along every parallel, true north-south distances), which can be turned on its side (rot = 90: north to the
   left, the Pacific along the bottom) or cut into north-up panels. All geometry comes from EP.data (data.json). */
"use strict";
const KMDEG = 111.195;
function cn05P(c, s, rot, box) {          // c = [lon, lat] at the box centre, s = px per km, rot = degrees anticlockwise
  const th = rot * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th), cx = box[0] + box[2] / 2, cy = box[1] + box[3] / 2;
  const P = (lon, lat) => { const x = (lon - c[0]) * Math.cos(lat * Math.PI / 180) * KMDEG, y = (lat - c[1]) * KMDEG;
    return [cx + (x * cs - y * sn) * s, cy - (x * sn + y * cs) * s]; };
  P.pxPerKm = s; P.s = s * KMDEG; P.rot = rot; return P;
}
function cn05Path(P, rings) { ctx.beginPath(); rings.forEach((ring) => ring.forEach(([x, y], i) => { const [a, b] = P(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); })); }
function cn05Rings() { return [EP.data.outline].concat(EP.data.islands); }
function cn05Prof(lat) { const pr = EP.data.profile; let best = pr[0]; for (const q of pr) if (Math.abs(q[0] - lat) < Math.abs(best[0] - lat)) best = q; return best; }
function cn05Ends(lat) { const pr = EP.data.prof_we; let best = pr[0]; for (const q of pr) if (Math.abs(q[0] - lat) < Math.abs(best[0] - lat)) best = q; return best; }
const CN05_ZCOL = ["#c9a86a", "#8fd19e", "#6fb7d6", "#a9b3c7"];
function cn05Zone(lat) { return lat > -32 ? 0 : lat > -38 ? 1 : lat > -44 ? 2 : 3; }
function cn05Label(P, ll, txt, dx, dy, o = {}) {
  const [x, y] = P(ll[0], ll[1]), tx = x + dx, ty = y + dy;
  if (dx || dy) { ctx.strokeStyle = "rgba(244,234,210,0.55)"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(tx, ty + (dy < 0 ? 8 : -26)); ctx.stroke(); }
  ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8;
  text(txt, tx, ty, { px: o.px || 28, weight: 700, align: o.align || "center", color: o.color || C.ink }); ctx.restore();
}

/* the Chile map, drawn through any projection P inside box */
function cn05Draw(t, d, p, P, box) {
  const D = EP.data;
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip();
  rect(box[0], box[1], box[2], box[3], "#101a30", 0);
  D.land.forEach((r) => poly(P, r, C.land, null));
  D.neighbours.forEach((n) => n.rings.forEach((r) => poly(P, r, null, "rgba(169,179,199,0.35)", 1.5)));
  cn05Path(P, cn05Rings()); ctx.fillStyle = C.landHi; ctx.fill();
  // fills clipped to Chile: latitude bands, the coastal strip
  if (p.bands || p.coastKm) {
    ctx.save(); cn05Path(P, cn05Rings()); ctx.clip();
    (p.bands || []).forEach(([a, b, col], i) => { const g = fadeIn(t, d * (p.bandsAt ?? 0.1) + i * (p.bandStep ?? 0.5), 0.6); if (g <= 0) return; ctx.globalAlpha = 0.8 * g;
      const ring = []; for (let lo = -80; lo <= -60; lo += 0.5) ring.push([lo, a]); for (let lo = -60; lo >= -80; lo -= 0.5) ring.push([lo, b]); poly(P, ring, col, null); ctx.globalAlpha = 1; });
    if (p.coastKm) { const g = fadeIn(t, d * (p.coastAt || 0.2), 1.0); ctx.globalAlpha = 0.9 * g; D.coast_lines.forEach((l) => pline(P, l, C.river, 2 * p.coastKm * P.pxPerKm)); ctx.globalAlpha = 1; }
    ctx.restore();
  }
  cn05Path(P, cn05Rings()); ctx.strokeStyle = C.gold; ctx.lineWidth = p.lw || 2; ctx.lineJoin = "round"; ctx.stroke();
  if (p.border) { const g = ease(prog(t, d * (p.borderAt ?? 0.15), d * (p.borderTo ?? 0.6)));
    D.border_lines.Argentina.forEach((l) => pline(P, l, C.gold, 6, g)); ["Bolivia", "Peru"].forEach((k) => D.border_lines[k].forEach((l) => pline(P, l, C.red, 6, g))); }
  if (p.rivers) { const g = fadeIn(t, d * (p.riversAt ?? 0.3), 0.8); ctx.globalAlpha = g; D.rivers.forEach((r) => pline(P, r.pts, C.river, 3)); ctx.globalAlpha = 1; }
  if (p.widths) p.widths.forEach((w, i) => { const g = fadeIn(t, d * (w.at || 0.3), 0.6); if (g <= 0) return; const e = cn05Ends(w.lat);
    ctx.globalAlpha = g; const [x1, y1] = P(e[1], w.lat), [x2, y2] = P(e[2], w.lat); line([[x1, y1], [x2, y2]], w.col || C.red, 5);
    ctx.globalAlpha = 1; });
  if (p.cities) {
    const cg = fadeIn(t, d * (p.citiesAt || 0.3), 0.8), rk = p.rk || 0.02;
    D.cities.filter((c) => c.pop_max >= (p.minPop || 0)).forEach((c) => { const [x, y] = P(c.lon, c.lat), r = Math.max(3, Math.sqrt(c.pop_max) * rk);
      ctx.globalAlpha = cg; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = p.zoneCol ? CN05_ZCOL[cn05Zone(c.lat)] : (p.dotCol || "rgba(232,193,112,0.9)"); ctx.fill();
      ctx.strokeStyle = C.bg; ctx.lineWidth = 1.5; ctx.stroke(); });
    ctx.globalAlpha = 1;
  }
  if (p.ticks) { ctx.globalAlpha = fadeIn(t, d * 0.05, 0.6); p.ticks.forEach((la) => { const e = cn05Ends(la), [x, y] = P(e[1] - (p.tickOff || 1.2), la);
      text(Math.abs(la) + "°S", x, y + 10, { px: 24, align: "center", color: C.dim }); }); ctx.globalAlpha = 1; }
  (p.labels || []).forEach((L, i) => { ctx.globalAlpha = fadeIn(t, d * (L[4] !== undefined ? L[4] : (p.labelsAt || 0.4)) + (L[4] !== undefined ? 0 : i * 0.12), 0.4);
    const c = D.cities.find((q) => q.name === L[0]); const ll = c ? [c.lon, c.lat] : L[5]; if (ll) cn05Label(P, ll, L[3] || L[0], L[1], L[2]); });
  (p.tags || []).forEach((T) => { ctx.globalAlpha = fadeIn(t, d * (T.at || 0.4), 0.5); const ll = T.eastOf !== undefined ? [cn05Ends(T.ll[1])[2] + T.eastOf, T.ll[1]] : T.ll, [x, y] = P(ll[0], ll[1]);
    ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8; text(T.txt, x + (T.dx || 0), y + (T.dy || 0), { px: T.px || 30, weight: 700, align: T.align || "center", color: T.col || C.ink, serif: T.serif }); ctx.restore(); });
  ctx.globalAlpha = 1; ctx.restore();
}
function cn05Frame(b, label) {            // the sheet frame without its fill, drawn over a map
  const [x, y, w, h] = b; rect(x, y, w, h, null, 4, "rgba(232,193,112,0.55)", 2);
  ctx.strokeStyle = C.gold; ctx.lineWidth = 3; [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([a, c, sx, sy]) => {
    ctx.beginPath(); ctx.moveTo(a + sx * 26, c); ctx.lineTo(a, c); ctx.lineTo(a, c + sy * 26); ctx.stroke(); });
  if (label) { const lw = measure(label.toUpperCase(), 22, false, 700) + 34; rect(x + 30, y - 17, lw, 34, C.gold, 3); text(label.toUpperCase(), x + 47, y + 8, { px: 22, weight: 700, color: C.bg }); }
}
function cn05Note(t, d, p, box) {
  if (!p.note) return; ctx.globalAlpha = fadeIn(t, d * (p.noteAt || 0.5), 0.6); const L = p.note, nh = 50 + L.length * 52, w = p.noteW || 640;
  const nx = p.noteX !== undefined ? p.noteX : box[0] + box[2] - w - 30, ny = p.noteY !== undefined ? p.noteY : box[1] + 30;
  rect(nx, ny, w, nh, "rgba(20,32,58,0.94)", 4, C.gold, 2);
  L.forEach((l, i) => text(l, nx + 30, ny + 62 + i * 52, { px: i === 0 ? 40 : 30, serif: i === 0, color: i === 0 ? C.gold : C.ink })); ctx.globalAlpha = 1;
}
function cn05Legend(t, d, p, x, y) { if (!p.legend) return; ctx.globalAlpha = fadeIn(t, d * (p.legendAt || 0.4), 0.5);
  let xx = x; p.legend.forEach((l) => { rect(xx, y, 28, 28, l.col, 14); text(l.txt, xx + 40, y + 24, { px: 28 }); xx += 70 + measure(l.txt, 28, false, 400); }); ctx.globalAlpha = 1; }
function cn05Scale(P, km, x, y, rot) { const L = km * P.pxPerKm; ctx.fillStyle = C.ink; ctx.fillRect(x, y, L, 4); ctx.fillRect(x, y - 10, 3, 14); ctx.fillRect(x + L - 3, y - 10, 3, 14);
  text(km.toLocaleString("en-US") + " km", x + L / 2, y - 16, { px: 24, align: "center" }); }

/* Chile on its side (or turning onto it). p.from / p.to = {c: [lon, lat], s: px per km, rot: degrees}; p.turn = [a, b] (fractions of d) */
S.cn05_side = (t, d, p) => {
  const box = p.box || [60, 120, 1800, 820], A = p.from || p.to, B = p.to || p.from, z = p.turn ? ease(prog(t, d * p.turn[0], d * p.turn[1])) : 1;
  const c = [lerp(A.c[0], B.c[0], z), lerp(A.c[1], B.c[1], z)], s = Math.exp(lerp(Math.log(A.s), Math.log(B.s), z)), rot = lerp(A.rot, B.rot, z);
  const P = cn05P(c, s, rot, box); cn05Draw(t, d, p, P, box);
  if (rot > 60) {    // compass: north is to the left
    ctx.globalAlpha = fadeIn(t, d * (p.turn ? p.turn[1] : 0.05), 0.5); const x = box[0] + 60, y = box[1] + 60;
    line([[x + 70, y], [x, y]], C.gold, 4); line([[x + 18, y - 14], [x, y], [x + 18, y + 14]], C.gold, 4); text("N", x - 22, y + 12, { px: 32, weight: 700, color: C.gold, align: "center" }); ctx.globalAlpha = 1; }
  if (p.scaleKm) cn05Scale(P, p.scaleKm, box[0] + box[2] - 60 - p.scaleKm * P.pxPerKm, box[1] + box[3] - 36);
  if (p.head) text(p.head, box[0], box[1] - 24, { px: 28, color: C.dim });
  cn05Note(t, d, p, box); cn05Legend(t, d, p, box[0] + 10, box[1] + box[3] + 24);
};

/* Chile cut into north-up panels, side by side, all at the same scale */
S.cn05_panels = (t, d, p) => {
  const segs = p.segs || [[-17.3, -30.2], [-30.2, -43.1], [-43.1, -56.0]], n = segs.length, gap = 40, x0 = p.x0 || 120, w = p.pw || 520, y0 = 160, h = 860;
  const s = h / ((segs[0][0] - segs[0][1]) * KMDEG);
  segs.forEach(([a, b], i) => { const box = [x0 + i * (w + gap), y0, w, h], la = (a + b) / 2; let lo = 0, k = 0;
    EP.data.prof_we.forEach((q) => { if (q[0] <= a && q[0] >= b) { lo += (q[1] + q[2]) / 2; k++; } });
    const P = cn05P([lo / k + (p.lonShift || 1.2), la], s, 0, box); cn05Draw(t, d, p, P, box);
    cn05Frame(box, `${Math.abs(a).toFixed(0)}°S – ${Math.abs(b).toFixed(0)}°S`);
    if (i === n - 1 && p.scaleKm) cn05Scale(P, p.scaleKm, box[0] + 30, box[1] + box[3] - 34); });
  if (p.head) text(p.head, x0, 124, { px: 28, color: C.dim });
  const bx = [x0, y0, n * w + (n - 1) * gap, h]; cn05Note(t, d, p, bx);
  if (p.side) { ctx.globalAlpha = fadeIn(t, d * (p.sideAt || 0.3), 0.6); const sx = x0 + n * (w + gap) + 10;
    p.side.forEach((l, i) => text(l, sx, 300 + i * 56, { px: i === 0 ? 44 : 30, serif: i === 0, color: i === 0 ? C.gold : (l.startsWith("■") ? C.ink : C.dim) })); ctx.globalAlpha = 1; }
};

/* Chile moved, at true size, onto another part of the world (rigid rotation of the sphere, computed in compute.py) */
S.cn05_overlay = (t, d, p) => {
  const O = EP.data.ov[p.set], box = p.box || [60, 150, 1800, 820], P = proj(p.view, box);
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip(); rect(box[0], box[1], box[2], box[3], "#101a30", 0);
  O.land.forEach((r) => poly(P, r, C.land, null)); O.neighbours.forEach((n) => n.rings.forEach((r) => poly(P, r, null, "rgba(169,179,199,0.45)", 1.5)));
  (O.marks || []).forEach((m, i) => { ctx.globalAlpha = fadeIn(t, d * 0.05 + i * 0.1, 0.4); const [x, y] = P(m.ll[0], m.ll[1]);
    ctx.beginPath(); ctx.arc(x, y, 7, 0, 7); ctx.fillStyle = C.ink; ctx.fill(); ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8;
    text(m.name, x + (m.dx || 14), y + (m.dy || 9), { px: 28, weight: 700, color: C.ink, align: m.align || "left" }); ctx.restore(); });
  const g = fadeIn(t, d * (p.chileAt || 0.2), 0.9); ctx.globalAlpha = g;
  O.chile.forEach((r) => poly(P, r, "rgba(232,119,90,0.40)", C.red, 3)); ctx.globalAlpha = 1;
  (p.ends || []).forEach((e, i) => { ctx.globalAlpha = fadeIn(t, d * (e.at || 0.5), 0.5); const ll = O[e.key], [x, y] = P(ll[0], ll[1]);
    ctx.beginPath(); ctx.arc(x, y, 10, 0, 7); ctx.fillStyle = C.gold; ctx.fill(); ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8;
    text(e.txt, x + (e.dx || 0), y + (e.dy || 0), { px: 30, weight: 700, color: C.gold, align: e.align || "center" }); ctx.restore(); });
  ctx.globalAlpha = 1; ctx.restore();
  if (p.scaleKm) { const L = p.scaleKm * P.pxPerKm, x = box[0] + 50, y = box[1] + box[3] - 40;     // north-south scale: true at every latitude here
    ctx.fillStyle = C.ink; ctx.fillRect(x, y - L, 4, L); ctx.fillRect(x - 7, y - L, 18, 3); ctx.fillRect(x - 7, y - 3, 18, 3); text(fmt(p.scaleKm) + " km", x + 20, y - L / 2 + 9, { px: 24 }); }
  if (p.head) text(p.head, box[0], box[1] - 20, { px: 28, color: C.dim });
  cn05Note(t, d, p, box); cn05Legend(t, d, p, box[0] + 10, box[1] + box[3] + 24);
};

/* width profile: east-west width of Chile on every parallel, north (left) to south (right) */
S.cn05_profile = (t, d, p) => {
  const pr = EP.data.profile, x0 = 230, x1 = 1760, y0 = 860, h = 560, ym = p.ymax || 450, la0 = -17.5, la1 = -56.0;
  const X = (la) => x0 + (la0 - la) / (la0 - la1) * (x1 - x0), Y = (v) => y0 - (v / ym) * h, g = ease(prog(t, d * 0.05, d * (p.sweep || 0.55))), lim = lerp(la0, la1, g);
  text(p.head, x0, 200, { px: 30, color: C.dim });
  ctx.fillStyle = C.line; for (let v = 100; v <= ym; v += 100) { ctx.fillRect(x0, Y(v), x1 - x0, 1); text(v + " km", x0 - 16, Y(v) + 9, { px: 24, color: C.dim, align: "right" }); }
  for (let la = -20; la >= -55; la -= 5) text(Math.abs(la) + "°S", X(la), y0 + 40, { px: 24, color: C.dim, align: "center" });
  text("north", x0, y0 + 84, { px: 24, color: C.dim }); text("south", x1, y0 + 84, { px: 24, color: C.dim, align: "right" });
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, X(lim), H); ctx.clip();
  ctx.beginPath(); ctx.moveTo(X(pr[pr.length - 1][0]), Y(0)); for (let i = pr.length - 1; i >= 0; i--) ctx.lineTo(X(pr[i][0]), Y(pr[i][1])); ctx.lineTo(X(pr[0][0]), Y(0)); ctx.closePath();
  ctx.fillStyle = "rgba(232,193,112,0.30)"; ctx.fill();
  ctx.strokeStyle = C.gold; ctx.lineWidth = 2.5; ctx.beginPath(); for (let i = pr.length - 1; i >= 0; i--) { const q = pr[i]; i === pr.length - 1 ? ctx.moveTo(X(q[0]), Y(q[1])) : ctx.lineTo(X(q[0]), Y(q[1])); } ctx.stroke();
  if (p.land) { ctx.strokeStyle = C.green; ctx.lineWidth = 2.5; ctx.beginPath(); for (let i = pr.length - 1; i >= 0; i--) { const q = pr[i]; i === pr.length - 1 ? ctx.moveTo(X(q[0]), Y(q[2])) : ctx.lineTo(X(q[0]), Y(q[2])); } ctx.stroke(); }
  ctx.restore(); ctx.fillStyle = C.ink; ctx.fillRect(x0, y0, x1 - x0, 2);
  if (p.median) { ctx.globalAlpha = fadeIn(t, d * (p.medianAt || 0.6), 0.5); line([[x0, Y(p.median[0])], [x1, Y(p.median[0])]], C.ink, 2, [10, 10]);
    const mw = measure(p.median[1], 28, false, 700) + 24; rect(x1 + 10 - mw, Y(p.median[0]) - 50, mw, 40, "rgba(20,32,58,0.92)", 4); text(p.median[1], x1, Y(p.median[0]) - 20, { px: 28, weight: 700, align: "right" }); ctx.globalAlpha = 1; }
  (p.marks || []).forEach((m) => { if (m.lat < lim) return; ctx.globalAlpha = fadeIn(t, d * 0.05 + (la0 - m.lat) / (la0 - la1) * d * ((p.sweep || 0.55) - 0.05), 0.4);
    const x = X(m.lat), y = Y(m.km); ctx.fillStyle = m.col || C.red; ctx.beginPath(); ctx.arc(x, y, 9, 0, 7); ctx.fill();
    text(m.txt, x + (m.dx || 0), y + (m.dy || -20), { px: 28, weight: 700, align: m.align || "center", color: m.col || C.red }); ctx.globalAlpha = 1; });
  if (p.legend) cn05Legend(t, d, p, x0, 960);
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.75, 0.5); text(p.foot, x0, 1010, { px: 26, color: C.dim }); ctx.globalAlpha = 1; }
};

/* every country squashed into a rectangle: as long as its longest straight line, as wide as area / length, all at one scale */
S.cn05_rects = (t, d, p) => {
  const rows = EP.data.shape.pick.filter((r) => p.names.includes(r.name)), x0 = 400, s = (p.w || 1150) / rows[0].L_km, y0 = p.y0 || 250;
  text(p.head, 150, y0 - 90, { px: 28, color: C.dim }); if (p.foot) text(p.foot, 150, y0 - 50, { px: 24, color: C.dim });
  let y = y0;
  rows.forEach((r, i) => { const st = d * (0.05 + i * (p.step || 0.07)), a = fadeIn(t, st, 0.5), gg = ease(prog(t, st, st + 0.9)), ww = r.L_km * s * gg, hh = Math.max(3, r.mean_width_km * s), me = r.name === "Chile";
    y += hh / 2 + 20; ctx.globalAlpha = a; text(r.name, x0 - 30, y + 12, { px: 34, weight: 700, align: "right", color: me ? C.gold : C.ink });
    rect(x0, y - hh / 2, ww, hh, me ? C.gold : "#a9b3c7", 2);
    text(`${(r.L_km / r.mean_width_km).toFixed(1)} to 1`, x0 + ww + 24, y + 14, { px: 36, weight: 700, color: me ? C.gold : C.ink });
    text(`${fmt(r.L_km)} km long, ${fmt(r.mean_width_km)} km wide on average`, x0, y + hh / 2 + 30, { px: 22, color: C.dim }); y += hh / 2 + 52; });
  ctx.globalAlpha = 1;
};

/* end card: names the next episode; no promise of a code link */
S.cn05_endcard = (t, d, p) => {
  text("Contour Notes", 150, 300, { px: 108, serif: true }); underline(154, 334, measure("Contour Notes", 108, true), C.gold, ease(prog(t, 0.3, 1.3)));
  text("Why places are the way they are, drawn from the data.", 154, 400, { px: 38, color: C.gold });
  text(p.next_label || "Next", 154, 560, { px: 30, color: C.dim });
  (p.next || []).forEach((l, i) => text(l, 154, 628 + i * 66, { px: 52, serif: true }));
  text("Sources, and how it was made, are in the description.", 154, 900, { px: 30, color: C.dim });
  ctx.setLineDash([10, 10]); rect(1220, 170, 560, 315, null, 6, C.faint, 3); ctx.beginPath(); ctx.arc(1500, 790, 170, 0, 7); ctx.strokeStyle = C.faint; ctx.stroke(); ctx.setLineDash([]);
};
