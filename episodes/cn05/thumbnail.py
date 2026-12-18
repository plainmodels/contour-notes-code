"""Draw the cn05 thumbnail (1280x720) with the channel engine and cn05/scenes.js: Chile on its side, true shape, plus two lines of type."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  S.cn05_side(99, 1, { to: { c: [-70.6, -36.7], s: 0.425, rot: 90 }, box: [0, 560, 1920, 520], lw: 3 });
  text('4,271 km LONG', 960, 250, { px: 190, serif: true, align: 'center', color: C.ink });
  text('about 173 km wide', 960, 420, { px: 110, serif: true, align: 'center', color: C.gold });
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
