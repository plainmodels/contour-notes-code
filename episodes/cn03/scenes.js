/* cn03 scenes (loaded after contour/engine/engine.js). Borders come from EP.data.borders: {k: c|o|p|m, c: continent code, pr, pts}.
   k: c = not straight, o = straight and slanted, p = straight along a parallel, m = straight along a meridian. */
const CN3 = { curved: "rgba(244,234,210,0.40)", oblique: "#f4ead2", latlon: "#e8c170", ocean: "#101a30" };

function cn03Draw(t, d, p, view, box) {
  const P = proj(view, box), D = EP.data, zoomK = Math.min(2.2, Math.max(1, P.s / 14));
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip();
  rect(box[0], box[1], box[2], box[3], CN3.ocean, 0);
  D.land.forEach((r) => poly(P, r, C.land, "rgba(169,179,199,0.30)", 1));
  (p.grat || []).forEach((g) => {                      // a parallel or meridian, dashed, labelled at the box edge
    ctx.globalAlpha = fadeIn(t, d * (p.gratAt || 0.1), 0.6); ctx.setLineDash([8, 10]);
    if (g.lat !== undefined) { const [a, b] = P(view[0] - 5, g.lat), [c] = P(view[2] + 5, g.lat); line([[a, b], [c, b]], "rgba(232,193,112,0.55)", 2, [8, 10]);
      text(g.lab, box[0] + box[2] - 14, b - 10, { px: 24, weight: 700, color: C.gold, align: "right" }); }
    else { const [a, b] = P(g.lon, view[1] - 5), [, c] = P(g.lon, view[3] + 5); line([[a, b], [a, c]], "rgba(232,193,112,0.55)", 2, [8, 10]);
      text(g.lab, a + 10, box[1] + 34 + (g.dy || 0), { px: 24, weight: 700, color: C.gold }); }
    ctx.setLineDash([]); ctx.globalAlpha = 1; });
  const B = D.borders.filter((b) => !p.conts || p.conts.includes(b.c)), hl = p.hl || null;
  const dim = (b) => (hl && !hl.includes(b.pr) ? 0.35 : 1);
  B.forEach((b) => { if (b.k === "c" || p.plain) { ctx.globalAlpha = dim(b); pline(P, b.pts, CN3.curved, 1.6 * zoomK); } });
  ctx.globalAlpha = 1;
  if (!p.plain) {
    const sg = p.straightAt === undefined ? 1 : ease(prog(t, d * p.straightAt, d * p.straightAt + (p.straightDur || 1.8)));
    const show = p.kinds || ["o", "p", "m"];
    B.forEach((b) => { if (b.k === "c" || !show.includes(b.k)) return; ctx.globalAlpha = dim(b);
      pline(P, b.pts, b.k === "o" ? CN3.oblique : CN3.latlon, (hl && hl.includes(b.pr) ? 5.5 : 4.2) * Math.min(1.5, zoomK), sg); });
    ctx.globalAlpha = 1;
  }
  if (p.places) {                                       // Natural Earth places: gold near a straight border, cream near another border
    const pg = fadeIn(t, d * (p.placesAt || 0.2), 0.8);
    D.places.forEach(([lon, lat, pop, near]) => { const [x, y] = P(lon, lat), r = Math.max(near ? 4.5 : 2.5, Math.sqrt(pop) * 0.0042 * zoomK);
      ctx.globalAlpha = pg * (near ? 0.95 : 0.35); ctx.beginPath(); ctx.arc(x, y, r, 0, 7);
      ctx.fillStyle = near === "s" ? C.gold : near === "c" ? C.ink : C.dim; ctx.fill(); });
    ctx.globalAlpha = 1;
  }
  (p.labels || []).forEach((a3, i) => { const L = D.labels[a3]; if (!L) return; const [x, y] = P(L[0], L[1]);
    ctx.globalAlpha = fadeIn(t, d * (p.labelsAt || 0.3) + i * 0.08, 0.5); ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 8;
    text(L[2].toUpperCase(), x, y + 8, { px: p.labelPx || 22, weight: 700, align: "center", color: C.dim }); ctx.restore(); });
  (p.tags || []).forEach((g, i) => { const [x, y] = P(g.lon, g.lat); ctx.globalAlpha = fadeIn(t, d * (g.at || 0.4), 0.5);
    ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 10; text(g.t, x, y, { px: g.px || 28, weight: 700, align: g.align || "left", color: g.col || C.ink }); ctx.restore(); });
  ctx.globalAlpha = 1; ctx.restore();
  if (p.scaleKm) { const L = p.scaleKm * P.pxPerKm, x = box[0] + 30, y = box[1] + box[3] - 30;
    ctx.fillStyle = C.ink; ctx.fillRect(x, y, L, 4); ctx.fillRect(x, y - 10, 3, 14); ctx.fillRect(x + L - 3, y - 10, 3, 14); text(p.scaleKm + " km", x + L / 2, y - 16, { px: 22, align: "center" }); }
  return P;
}

S.cn03_map = (t, d, p) => {
  const box = p.box || [140, 130, 1640, 860], z = p.view2 ? ease(prog(t, d * (p.zfrom || 0.1), d * (p.zto || 0.6))) : 0;
  const view = p.view2 ? lerpView(p.view, p.view2, z) : p.view;
  cn03Draw(t, d, p, view, box);
  if (p.head) text(p.head, box[0], box[1] - 22, { px: 28, color: C.dim });
  if (p.note) { ctx.globalAlpha = fadeIn(t, d * (p.noteAt || 0.5), 0.6); const [nx, ny] = p.notePos || [1180, 220], nw = p.noteW || 640, lines = p.note, nh = 50 + lines.length * 56;
    rect(nx, ny, nw, nh, "rgba(20,32,58,0.94)", 4, C.gold, 2);
    lines.forEach((l, i) => text(l, nx + 30, ny + 66 + i * 56, { px: i === 0 ? 44 : 32, serif: i === 0, color: i === 0 ? C.gold : C.ink })); ctx.globalAlpha = 1; }
  if (p.legend) { const [lx, ly] = p.legendPos || [box[0] + 10, box[1] + box[3] + 22]; ctx.globalAlpha = fadeIn(t, d * (p.legendAt || 0.3), 0.5);
    p.legend.forEach((l, i) => { const y = p.legendCol ? ly + i * 46 : ly, x = p.legendCol ? lx : lx + i * 470;
      rect(x, y + 10, 44, l.thin ? 3 : 7, l.col, 2); text(l.txt, x + 60, y + 24, { px: 28 }); }); ctx.globalAlpha = 1; }
};

/* three maps side by side, same rule everywhere */
S.cn03_panels = (t, d, p) => {
  const n = p.panels.length, gap = 40, w = (W - 240 - gap * (n - 1)) / n, y = p.y || 200, h = p.h || 700;
  if (p.head) text(p.head, 120, y - 40, { px: 30, color: C.dim });
  p.panels.forEach((q, i) => { const x = 120 + i * (w + gap), a = fadeIn(t, d * (0.05 + i * 0.12), 0.6); ctx.globalAlpha = a;
    cn03Draw(t, d, Object.assign({ straightAt: 0.1 + i * 0.12 }, q), q.view, [x, y, w, h]);
    ctx.globalAlpha = a; rect(x, y, w, h, null, 3, "rgba(232,193,112,0.55)", 2);
    text(q.title, x + w / 2, y + h + 56, { px: 38, serif: true, align: "center" }); if (q.sub) text(q.sub, x + w / 2, y + h + 100, { px: 28, align: "center", color: C.gold, weight: 700 }); });
  ctx.globalAlpha = 1;
};

/* the rule, shown on two real borders drawn from the data at their own scale */
S.cn03_method = (t, d, p) => {
  const M = EP.data.method, panels = [[M.left, p.left], [M.right, p.right]];
  if (p.head) text(p.head, 160, 190, { px: 30, color: C.dim });
  panels.forEach(([m, lab], i) => {
    const x = 160 + i * 820, y = 250, w = 780, h = 560, a = fadeIn(t, d * (0.04 + i * 0.3), 0.6); ctx.globalAlpha = a;
    sheet(x, y, w, h, m.name);
    const xs = m.pts.map((q) => q[0]), ys = m.pts.map((q) => q[1]), pad = 0.25;
    const view = [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad], P = proj(view, [x + 40, y + 50, w - 80, h - 120]);
    const g = ease(prog(t, d * (0.06 + i * 0.3), d * (0.06 + i * 0.3) + 2));
    pline(P, m.pts, i === 0 ? CN3.oblique : C.river, 4, g);
    m.pts.forEach((q, k) => { if (k / (m.pts.length - 1) > g) return; const [px, py] = P(q[0], q[1]); ctx.beginPath(); ctx.arc(px, py, 5, 0, 7); ctx.fillStyle = C.gold; ctx.fill(); });
    const L = 50 * P.pxPerKm, bx = x + 40, by = y + h - 40; ctx.fillStyle = C.ink; ctx.fillRect(bx, by, L, 4); text("50 km", bx + L + 12, by + 8, { px: 22 });
    ctx.globalAlpha = fadeIn(t, d * (0.2 + i * 0.3), 0.6);
    lab.forEach((l, k) => text(l, x + w / 2, y + h + 60 + k * 46, { px: k ? 30 : 36, weight: 700, align: "center", color: k ? C.dim : (i === 0 ? C.gold : C.ink) }));
  });
  ctx.globalAlpha = 1;
};

/* lines against further simplification: one line per continent */
S.cn03_curve = (t, d, p) => {
  const R = EP.data.simplify, x0 = 300, y0 = 860, w = 1240, h = 560, xs = R.map((r) => r.km), X = (i) => x0 + (i / (xs.length - 1)) * w, Y = (v) => y0 - v * h;
  text(p.head, x0 - 80, 200, { px: 30, color: C.dim });
  ctx.fillStyle = C.line; [0.25, 0.5, 0.75, 1].forEach((v) => { ctx.fillRect(x0, Y(v), w, 1); text(Math.round(v * 100) + "%", x0 - 16, Y(v) + 9, { px: 24, color: C.dim, align: "right" }); });
  xs.forEach((k, i) => text(i ? `${k} km` : "as published", X(i), y0 + 42, { px: 24, color: C.dim, align: "center" }));
  text(p.xlab, x0 + w / 2, y0 + 92, { px: 26, color: C.dim, align: "center" });
  ctx.fillStyle = C.ink; ctx.fillRect(x0, y0, w, 2);
  const g = ease(prog(t, d * 0.08, d * 0.6));
  p.series.forEach((s, j) => { ctx.strokeStyle = s.col; ctx.lineWidth = s.lw || 5; ctx.lineJoin = "round"; ctx.beginPath();
    const n = g * (xs.length - 1); for (let i = 0; i <= Math.floor(n); i++) { const v = R[i][s.c].straight; i ? ctx.lineTo(X(i), Y(v)) : ctx.moveTo(X(i), Y(v)); }
    const i0 = Math.floor(n), f = n - i0; if (i0 < xs.length - 1) ctx.lineTo(lerp(X(i0), X(i0 + 1), f), Y(lerp(R[i0][s.c].straight, R[i0 + 1][s.c].straight, f))); ctx.stroke();
    if (g > 0.98) { const v = R[xs.length - 1][s.c].straight; text(s.label, X(xs.length - 1) + 18, Y(v) + 10 + (s.dy || 0), { px: 28, weight: 700, color: s.col }); }
    const v0 = R[0][s.c].straight; ctx.globalAlpha = fadeIn(t, d * 0.05, 0.4); ctx.fillStyle = s.col; ctx.beginPath(); ctx.arc(X(0), Y(v0), 7, 0, 7); ctx.fill(); ctx.globalAlpha = 1; });
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.7, 0.5); text(p.foot, x0 - 80, y0 + 150, { px: 28, color: C.dim }); ctx.globalAlpha = 1; }
};

/* end card without promising a code link */
S.cn03_endcard = (t, d, p) => {
  text("Contour Notes", 150, 300, { px: 108, serif: true }); underline(154, 334, measure("Contour Notes", 108, true), C.gold, ease(prog(t, 0.3, 1.3)));
  text("Why places are the way they are, drawn from the data.", 154, 400, { px: 38, color: C.gold });
  text(p.next_label || "Next", 154, 560, { px: 30, color: C.dim });
  (p.next || []).forEach((l, i) => text(l, 154, 628 + i * 66, { px: 52, serif: true }));
  text("Sources, and how it was made, are in the description.", 154, 900, { px: 30, color: C.dim });
  ctx.setLineDash([10, 10]); rect(1220, 170, 560, 315, null, 6, C.faint, 3); ctx.beginPath(); ctx.arc(1500, 790, 170, 0, 7); ctx.strokeStyle = C.faint; ctx.stroke(); ctx.setLineDash([]);
};
