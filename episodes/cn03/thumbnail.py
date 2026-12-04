"""Draw the cn03 thumbnail (1280x720) with the channel engine: Africa's real borders with the straight stretches, plus type."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  cn03Draw(99, 1, { conts: ['AF'] }, [-19.0, -36.0, 53.0, 38.0], [20, 20, 1060, 1040]);
  const pc = (EP.data.by_continent.Africa.straight_share * 100).toFixed(0) + '%';
  text(pc, 1150, 400, { px: 300, serif: true, color: C.gold });
  text('RULER-', 1160, 560, { px: 118, serif: true, color: C.ink }); text('STRAIGHT', 1160, 690, { px: 118, serif: true, color: C.ink });
  text("of Africa's borders,", 1165, 800, { px: 64, serif: true, color: C.gold }); text('measured', 1165, 880, { px: 64, serif: true, color: C.gold });
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
