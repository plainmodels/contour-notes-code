"""Draw the cn04 thumbnail (1280x720) with the channel engine and cn04 scenes: Russia's coast, Arctic part in red, near-city coast in green."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  S.cn04_map(99, 1, { view: { c: [94, 65.5], w: 9000 }, box: [0, 40, 1290, 1000], coast: 'arctic', coastW: 4, near: true, nearMin: 12, circle: true, circleLabel: false, graticule: false });
  text('3%', 1290, 420, { px: 290, serif: true, color: C.green });
  text('USABLE', 1300, 540, { px: 100, serif: true, color: C.ink });
  text('COAST', 1300, 650, { px: 100, serif: true, color: C.ink });
  text('of 52,000 km', 1300, 760, { px: 64, serif: true, color: C.gold });
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
