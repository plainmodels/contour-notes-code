"""Draw the cn02 thumbnail (1280x720) with the channel engine and cn02/scenes.js: Canada with the 160 km band, plus type."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  S.cn02_map(99, 1, { view: [-141.0, 41.0, -52.0, 83.5], box: [0, 60, 1180, 1000], band: 160, bandAt: 0, cities: true, citiesAt: 0, colourNear: true, nearKm: 160, rk: 0.010 });
  text('90%?', 1200, 360, { px: 250, serif: true, color: C.gold });
  text('I measured it:', 1215, 490, { px: 72, serif: true, color: C.ink });
  text('80% of city', 1215, 640, { px: 96, serif: true, color: C.green }); text('dwellers', 1215, 750, { px: 96, serif: true, color: C.green });
  text('within 160 km', 1215, 870, { px: 72, serif: true, color: C.ink });
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
