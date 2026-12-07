"""Cut a story's pictures into animation layers (no extra tools: PIL + OpenCV inpaint).
Reads art/stories/<story>/layers.json (see its _note) and writes art/stories/<story>/layers/<name>.png|jpg.
Usage: python3 scripts/make_layers.py art/stories/<story>"""
import json, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

D = Path(sys.argv[1]); spec = json.loads((D / "layers.json").read_text()); out = D / "layers"; out.mkdir(exist_ok=True)


def mask(size, polys, minus=(), feather=6):
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([tuple(q) for q in p], fill=255)
    for p in minus: d.polygon([tuple(q) for q in p], fill=0)
    return m.filter(ImageFilter.GaussianBlur(feather)) if feather else m


for name, s in spec.items():
    if name.startswith("_"): continue
    im = Image.open(D / f"{s['img']}.jpg").convert("RGB"); W, H = im.size
    if s["kind"] == "cut":
        m = mask((W, H), [s["poly"]], s.get("minus", []), 3)
        o = im.convert("RGBA"); o.putalpha(m); o.save(out / f"{name}.png")
    elif s["kind"] in ("cover", "base"):
        polys = s.get("polys") or [s["poly"]]
        hard = np.array(mask((W, H), polys, s.get("minus", []), 0).filter(ImageFilter.MaxFilter(9)))
        filled = cv2.inpaint(np.array(im), (hard > 0).astype(np.uint8) * 255, 15, cv2.INPAINT_TELEA)
        filled = Image.fromarray(cv2.GaussianBlur(filled, (0, 0), 3) if s["kind"] == "cover" else filled)
        if s["kind"] == "base":
            Image.composite(filled, im, mask((W, H), polys, (), 4)).save(out / f"{name}.jpg", quality=92)
        else:
            k = float(s.get("dark", .5)); filled = Image.eval(filled, lambda v: int(v * k))
            o = filled.convert("RGBA"); o.putalpha(mask((W, H), polys, s.get("minus", []), 8)); o.save(out / f"{name}.png")
    print(name, "ok")
