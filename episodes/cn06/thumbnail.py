"""Draw the cn06 thumbnail (1280x720) with the channel engine and cn06/scenes.js: India coloured by the largest language of
each 2011 State/UT (India's official outline, the not-enumerated area hatched), plus two lines of type."""
import base64, pathlib, sys
sys.path.insert(0, "youtube/pipeline")
from playwright.sync_api import sync_playwright
import render
ep = pathlib.Path(__file__).resolve().parent
JS = r"""() => {
  const big = document.createElement('canvas'); big.width = W; big.height = H; const keep = ctx; ctx = big.getContext('2d');
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(background(), 0, 0);
  S.cn06_map(99, 1, { view: [66.5, 6.2, 98.5, 37.4], box: [30, 20, 1040, 1040], key: 'lang', hatch: false, scale: false, labels: [] });
  text('121', 1490, 430, { px: 300, serif: true, align: 'center', color: C.gold });
  text('LANGUAGES', 1490, 560, { px: 100, serif: true, align: 'center', color: C.ink });
  text('one census, mapped', 1490, 700, { px: 64, align: 'center', color: C.ink });
  ctx = keep; const c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(big, 0, 0, 1280, 720);
  return c.toDataURL('image/png').split(',')[1]; }"""
with sync_playwright() as pw:
    b, p = render.open_page(pw, render.write_page(ep))
    (ep / "publish").mkdir(exist_ok=True); out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
