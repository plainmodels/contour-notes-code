/* cn06 (India's languages) scenes, loaded after contour/engine/engine.js. Every map is drawn from EP.data (data.json):
   the 2011 States/UTs as Natural Earth 1:10m polygons (Telangana inside Andhra Pradesh and Ladakh inside Jammu & Kashmir,
   as in 2011), India's official outline (Natural Earth, India's point of view), and the neighbours. The part of the official
   outline that is in no state polygon is hatched: it was not enumerated in the 2011 census. */
"use strict";
const CN06_HATCH_TXT = "inside India's official boundary; not enumerated in the 2011 census";
function cn06Hex(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function cn06Mix(a, b, x) { const A = cn06Hex(a), B = cn06Hex(b); x = clamp(x); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], x)).toString(16).padStart(2, "0")).join(""); }
function cn06Path(P, rings) { ctx.beginPath(); rings.forEach((ring) => ring.forEach(([x, y], i) => { const [a, b] = P(x, y); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); })); ctx.closePath(); }
function cn06Unit(u) { return EP.data.units.find((q) => q.u === u); }
function cn06Hatch(x, y, w, h, col, gap) {
  ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.beginPath();
  for (let k = -h; k < w; k += gap) { ctx.moveTo(x + k, y + h); ctx.lineTo(x + k + h, y); } ctx.stroke();
}
function cn06Fill(u, key, p) {                // the colour of one unit for a fill key
  if (key === "plain") return C.landHi;
  if (key === "seq") { const v = u[p.seq.key], g = clamp((v - (p.seq.min || 0)) / (p.seq.max - (p.seq.min || 0))); return cn06Mix("#2a3d63", p.seq.col || C.gold, Math.pow(g, p.seq.gamma || 1)); }
  return u["col_" + key];
}
function cn06Label(P, ll, txt, o = {}) {
  const [x, y] = P(ll[0], ll[1]), tx = x + (o.dx || 0), ty = y + (o.dy || 0);
  if (o.lead) { ctx.strokeStyle = "rgba(244,234,210,0.6)"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(tx, ty - 8); ctx.stroke(); ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(x, y, 3, 0, 7); ctx.fill(); }
  ctx.save(); ctx.shadowColor = "rgba(8,12,24,0.95)"; ctx.shadowBlur = 7;
  const lines = String(txt).split("\n"); lines.forEach((l, i) => text(l, tx, ty + i * ((o.px || 24) + 4), { px: o.px || 24, weight: i ? 400 : 700, align: o.align || "center", color: o.color || C.ink }));
  ctx.restore();
}
/* the India map: p.view [lon0, lat0, lon1, lat1], p.view2 (zoom), p.box, p.key ("lang" | "mt" | "fam" | "seq" | "plain"), p.key2 + p.swap [a, b]
   (crossfade, fractions of the beat), p.seq {key, max, col}, p.labels / p.labels2 [[unit or [lon, lat], text, dx, dy, px, lead]],
   p.hl {units, col, at}, p.only [units] (the rest drawn plain), p.legend [{col | hatch, txt}], p.panel {x, y, w, lines, at}, p.head */
S.cn06_map = (t, d, p) => {
  const D = EP.data, box = p.box || [60, 132, 1000, 908], z = p.view2 ? ease(prog(t, d * (p.zfrom ?? 0.05), d * (p.zto ?? 0.4))) : 0;
  const view = p.view2 ? lerpView(p.view, p.view2, z) : (p.view || [66.0, 6.0, 99.0, 37.6]), P = proj(view, box);
  ctx.save(); ctx.beginPath(); ctx.rect(box[0], box[1], box[2], box[3]); ctx.clip();
  rect(box[0], box[1], box[2], box[3], "#101a30", 0);
  D.neighbours.forEach((n) => { cn06Path(P, n.rings); ctx.fillStyle = C.land; ctx.fill(); ctx.strokeStyle = "rgba(169,179,199,0.35)"; ctx.lineWidth = 1.2; ctx.stroke(); });
  cn06Path(P, D.outline); ctx.fillStyle = "#1d2c4d"; ctx.fill();
  ctx.save(); cn06Path(P, D.outline); ctx.clip(); cn06Hatch(box[0], box[1], box[2], box[3], "rgba(244,234,210,0.32)", 11); ctx.restore();
  const g = p.key2 ? ease(prog(t, d * p.swap[0], d * p.swap[1])) : 0, fin = fadeIn(t, d * (p.fillAt ?? 0.02), 0.8);
  D.units.forEach((u) => {
    let col = cn06Fill(u, p.key || "lang", p);
    if (p.key2) { const c2 = cn06Fill(u, p.key2, Object.assign({}, p, p.seq2 ? { seq: p.seq2 } : {})); if (c2 !== col) col = cn06Mix(col, c2, g); }
    if (p.only && !p.only.includes(u.u)) col = C.landHi;
    if (fin < 1) col = cn06Mix(C.landHi, col, fin);
    cn06Path(P, u.rings); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = "rgba(20,32,58,0.9)"; ctx.lineWidth = 1.3; ctx.stroke();
  });
  cn06Path(P, D.outline); ctx.strokeStyle = C.gold; ctx.lineWidth = 2.5; ctx.stroke();
  if (p.hl) { const a = fadeIn(t, d * (p.hl.at ?? 0.3), 0.6); ctx.globalAlpha = a;
    p.hl.units.forEach((uu) => { const u = cn06Unit(uu); cn06Path(P, u.rings); ctx.strokeStyle = p.hl.col || C.red; ctx.lineWidth = p.hl.lw || 4.5; ctx.lineJoin = "round"; ctx.stroke(); }); ctx.globalAlpha = 1; }
  const lab = (L, a) => (L || []).forEach(([w, txt, dx, dy, px, lead], i) => {
    const ll = Array.isArray(w) ? w : cn06Unit(w).lab; ctx.globalAlpha = a * fadeIn(t, d * (p.labelsAt ?? 0.25) + i * (p.labelStep ?? 0.06), 0.4);
    cn06Label(P, ll, txt, { dx, dy, px: px || p.labelPx || 24, lead, color: p.labelCol }); });
  lab(p.labels, p.key2 && p.labels2 ? 1 - g : 1); if (p.labels2) lab(p.labels2, g);
  ctx.globalAlpha = 1; ctx.restore();
  ctx.strokeStyle = "rgba(232,193,112,0.55)"; ctx.lineWidth = 2; ctx.strokeRect(box[0], box[1], box[2], box[3]);
  if (p.scale !== false) { const km = p.scaleKm || 500, Lp = km * P.pxPerKm, x = box[0] + 30, y = box[1] + box[3] - 30;
    ctx.fillStyle = C.ink; ctx.fillRect(x, y, Lp, 4); ctx.fillRect(x, y - 10, 3, 14); ctx.fillRect(x + Lp - 3, y - 10, 3, 14); text(km + " km", x + Lp / 2, y - 16, { px: 22, align: "center" }); }
  if (p.head) text(p.head, box[0], box[1] - 14, { px: 23, color: C.dim });
  const px0 = box[0] + box[2] + 50, pw = W - 60 - px0;
  if (p.panel) { const pn = p.panel; ctx.globalAlpha = fadeIn(t, d * (pn.at ?? 0.15), 0.6); let y = pn.y || 230;
    pn.lines.forEach((l) => { const o = typeof l === "string" ? { t: l } : l; const px = o.px || 34;
      if (o.gap) { y += o.gap; return; }
      ctx.globalAlpha = fadeIn(t, d * (o.at ?? pn.at ?? 0.15), 0.6);
      text(o.t, px0, y, { px, serif: !!o.serif, weight: o.w || (o.serif ? 700 : 400), color: o.col || C.ink }); y += px * 1.32; });
    ctx.globalAlpha = 1; }
  const legend = (p.legend || []).concat(p.hatch === false ? [] : [{ hatch: true, txt: CN06_HATCH_TXT }]);
  const ly0 = p.legendY || (box[1] + box[3] - legend.length * 46 + 10);
  legend.forEach((l, i) => { ctx.globalAlpha = fadeIn(t, d * (l.at ?? p.legendAt ?? 0.3), 0.5); const y = ly0 + i * 46;
    if (l.hatch) { rect(px0, y - 26, 34, 34, "#1d2c4d", 3); ctx.save(); ctx.beginPath(); ctx.rect(px0, y - 26, 34, 34); ctx.clip(); cn06Hatch(px0, y - 26, 34, 34, "rgba(244,234,210,0.6)", 8); ctx.restore(); rect(px0, y - 26, 34, 34, null, 3, C.gold, 1.5); }
    else if (l.line) { ctx.strokeStyle = l.col; ctx.lineWidth = 4.5; ctx.strokeRect(px0 + 2, y - 24, 30, 30); }
    else rect(px0, y - 26, 34, 34, l.col, 3);
    const lines = l.txt.length > 46 ? [l.txt.slice(0, l.txt.lastIndexOf(" ", 46)), l.txt.slice(l.txt.lastIndexOf(" ", 46) + 1)] : [l.txt];
    lines.forEach((s, j) => text(s, px0 + 50, y + j * 26 - (lines.length - 1) * 12, { px: lines.length > 1 ? 22 : 26, color: l.hatch ? C.dim : C.ink })); });
  ctx.globalAlpha = 1;
  if (p.ramp) { const r = p.ramp, x = px0, y = r.y || 760, w = Math.min(pw, 600); ctx.globalAlpha = fadeIn(t, d * (r.at ?? 0.3), 0.5);
    for (let i = 0; i < 60; i++) { ctx.fillStyle = cn06Mix("#2a3d63", r.col || C.gold, Math.pow(i / 59, r.gamma || 1)); ctx.fillRect(x + (i * w) / 60, y, w / 60 + 1, 30); }
    rect(x, y, w, 30, null, 2, C.line, 1); text(r.lo, x, y + 62, { px: 24, color: C.dim }); text(r.hi, x + w, y + 62, { px: 24, color: C.dim, align: "right" });
    if (r.title) text(r.title, x, y - 16, { px: 26, color: C.ink }); ctx.globalAlpha = 1; }
};

/* the census funnel: from names written down to languages. p.rows = [{n, txt, sub, frac}] */
S.cn06_funnel = (t, d, p) => {
  const x0 = 240, w0 = 1440, y0 = 230, lh = 168;
  if (p.head) text(p.head, x0, 180, { px: 28, color: C.dim });
  p.rows.forEach((r, i) => { const s = d * (0.04 + i * (p.step || 0.17)), a = fadeIn(t, s, 0.5), g = ease(prog(t, s, s + 0.9)), y = y0 + i * lh, w = w0 * r.frac * g;
    ctx.globalAlpha = a; rect(x0, y, w0, 112, C.bg2, 4, C.line, 1); rect(x0, y, Math.max(6, w), 112, i === p.rows.length - 1 ? "rgba(232,193,112,0.9)" : "rgba(232,193,112,0.42)", 4);
    text(r.n, x0 + 30, y + 76, { px: 64, serif: true, color: C.ink });
    text(r.txt, x0 + 330, y + 52, { px: 34, weight: 700, color: C.ink });
    if (r.sub) text(r.sub, x0 + 330, y + 92, { px: 26, color: C.dim }); });
  ctx.globalAlpha = 1; if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.8, 0.5); text(p.foot, x0, y0 + p.rows.length * lh + 30, { px: 28, color: C.dim }); ctx.globalAlpha = 1; }
};

/* hbars with an optional faint "of 100%" track and a note column (for shares) */
S.cn06_bars = (t, d, p) => {
  const R = p.rows, x0 = p.x0 || 640, y0 = p.y0 || 250, lh = p.lh || 76, bw = p.bw || 900, max = p.max || 1, bh = p.bh || 50;
  text(p.head, 200, y0 - 50, { px: 28, color: C.dim });
  R.forEach((r, i) => { const s = d * (0.05 + i * (p.step || 0.05)), a = fadeIn(t, s, 0.5), g = ease(prog(t, s, s + 0.9)), y = y0 + i * lh; ctx.globalAlpha = a;
    text(r.label, x0 - 26, y + bh / 2 + 11, { px: p.px || 32, align: "right", weight: 700, color: r.lcol || C.ink });
    if (p.track) rect(x0, y + 4, bw, bh - 8, "rgba(244,234,210,0.06)", 3);
    const len = Math.max(r.value > 0 ? 4 : 0, (r.value / max) * bw * g); rect(x0, y, len, bh, r.col || C.gold, 3);
    if (r.hatch) { ctx.save(); ctx.beginPath(); ctx.rect(x0, y, len, bh); ctx.clip(); cn06Hatch(x0, y, len, bh, "rgba(20,32,58,0.55)", 10); ctx.restore(); }
    text(r.txt, x0 + len + 18, y + bh / 2 + 13, { px: p.tpx || 36, weight: 700, color: r.tcol || C.ink }); });
  ctx.globalAlpha = 1; if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.75, 0.5); text(p.foot, 200, y0 + R.length * lh + 34, { px: 26, color: C.dim }); ctx.globalAlpha = 1; }
};

S.cn06_endcard = (t, d, p) => {
  text("Contour Notes", 150, 300, { px: 108, serif: true }); underline(154, 334, measure("Contour Notes", 108, true), C.gold, ease(prog(t, 0.3, 1.3)));
  text("Why places are the way they are, drawn from the data.", 154, 400, { px: 38, color: C.gold });
  text(p.next_label || "Next", 154, 560, { px: 30, color: C.dim });
  (p.next || []).forEach((l, i) => text(l, 154, 628 + i * 66, { px: 52, serif: true }));
  text("Census data: Office of the Registrar General & Census Commissioner, India.", 154, 880, { px: 28, color: C.dim });
  text("Sources, and how this was made, are in the description.", 154, 922, { px: 28, color: C.dim });
  ctx.setLineDash([10, 10]); rect(1220, 170, 560, 315, null, 6, C.faint, 3); ctx.beginPath(); ctx.arc(1500, 790, 170, 0, 7); ctx.strokeStyle = C.faint; ctx.stroke(); ctx.setLineDash([]);
};
