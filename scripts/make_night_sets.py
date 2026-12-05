"""
Interim painted night sets for the horror skits, made from the painted day sets (no image model needed):
  hostel_room  <- bedroom: hostel-green walls, the window becomes a barred night window with moon and trees
  warden_room  <- livingroom: the wall TV becomes a barred night window, walls aged and darker
Replace engine/assets/bg/<name>.jpg with a real painting (art/requests.json prompts) when one is available.
Usage: python3 scripts/make_night_sets.py
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

ROOT = Path(__file__).resolve().parent.parent
BG = ROOT / "engine" / "assets" / "bg"


def night_sky(w, h, moon=(0.7, 0.3), seed=1):
    rnd = random.Random(seed)
    sky = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(sky)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(14 + 20 * k), int(22 + 30 * k), int(52 + 40 * k)))
    for _ in range(40):
        x, y = rnd.randrange(w), rnd.randrange(int(h * .6))
        r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 235, 255))
    mx, my, mr = int(w * moon[0]), int(h * moon[1]), int(min(w, h) * .11)
    glow = Image.new("L", (w, h), 0); ImageDraw.Draw(glow).ellipse([mx - mr * 3, my - mr * 3, mx + mr * 3, my + mr * 3], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(mr))
    sky = Image.composite(Image.new("RGB", (w, h), (190, 205, 240)), sky, glow)
    d = ImageDraw.Draw(sky)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(240, 240, 228))
    for (dx, dy, rr) in [(-.3, -.2, .2), (.3, .25, .14), (.05, .4, .1)]:
        d.ellipse([mx + dx * mr - rr * mr, my + dy * mr - rr * mr, mx + dx * mr + rr * mr, my + dy * mr + rr * mr], fill=(214, 214, 204))
    # dark tree line and a bare branch
    for k in range(9):
        cx = int(w * (k / 8)) + rnd.randint(-20, 20); r = rnd.randint(int(h * .1), int(h * .18))
        d.ellipse([cx - r, h - r * .9, cx + r, h + r], fill=(10, 20, 22))
    d.line([(0, int(h * .35)), (int(w * .35), int(h * .45)), (int(w * .5), int(h * .38))], fill=(8, 12, 18), width=6)
    return sky.filter(ImageFilter.GaussianBlur(1.2))


def bars(img, box, n, color=(30, 32, 36)):
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = box
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / (n + 1)
        d.rectangle([x - 6, y0, x + 6, y1], fill=color)
        d.line([(x - 3, y0), (x - 3, y1)], fill=(80, 84, 92), width=2)
    d.rectangle([x0, y0 + (y1 - y0) * .5 - 5, x1, y0 + (y1 - y0) * .5 + 5], fill=color)


def recolor(im, tint, amount, dark):
    t = Image.new("RGB", im.size, tint)
    g = ImageEnhance.Color(im).enhance(.55)
    out = Image.blend(g, ImageChops.multiply(g, t), amount)
    return ImageEnhance.Brightness(out).enhance(dark)


def stains(im, boxes, seed=3):
    rnd = random.Random(seed); m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
    for (x0, y0, x1, y1) in boxes:
        for _ in range(7):
            x, y = rnd.randint(x0, x1), rnd.randint(y0, y1); r = rnd.randint(30, 90)
            d.ellipse([x - r, y - r * .6, x + r, y + r * 1.4], fill=rnd.randint(30, 70))
    m = m.filter(ImageFilter.GaussianBlur(25))
    return Image.composite(Image.new("RGB", im.size, (70, 66, 48)), im, m)


def hostel_room():
    im = Image.open(BG / "bedroom.jpg").convert("RGB")
    im = recolor(im, (190, 225, 200), .75, .78)
    im = stains(im, [(40, 820, 560, 1180), (620, 240, 1060, 330), (320, 300, 560, 600)])
    win = (598, 330, 1004, 786)
    w, h = win[2] - win[0], win[3] - win[1]
    im.paste(night_sky(w, h, (0.66, 0.3), 7), win[:2])
    bars(im, win, 5)
    d = ImageDraw.Draw(im); d.rectangle(win, outline=(44, 40, 34), width=10)
    d.line([(win[0] + w // 2, win[1]), (win[0] + w // 2, win[3])], fill=(44, 40, 34), width=10)
    # moonlight falling on the floor from the window
    lm = Image.new("L", im.size, 0); ImageDraw.Draw(lm).polygon([(win[0], win[3]), (win[2], win[3]), (win[2] - 120, 1700), (win[0] - 260, 1700)], fill=60)
    im = Image.composite(Image.new("RGB", im.size, (170, 190, 235)), im, lm.filter(ImageFilter.GaussianBlur(40)))
    im.save(BG / "hostel_room.jpg", quality=90)
    (BG / "hostel_room.json").write_text(json.dumps({"light": [800, 560], "windows": [[win[0], win[1], w, h]]}))


def warden_room():
    im = Image.open(BG / "livingroom.jpg").convert("RGB")
    im = recolor(im, (225, 205, 165), .6, .8)
    im = stains(im, [(520, 300, 1000, 560), (40, 900, 500, 1150)], 5)
    quad = [(14, 487), (490, 520), (490, 868), (14, 873)]    # the TV becomes a barred window
    x0, y0, x1, y1 = 14, 487, 490, 873
    sky = night_sky(x1 - x0, y1 - y0, (0.3, 0.3), 11)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(quad, fill=255)
    layer = im.copy(); layer.paste(sky, (x0, y0))
    im = Image.composite(layer, im, m)
    d = ImageDraw.Draw(im)
    for i in range(1, 6):
        x = x0 + (x1 - x0) * i / 6
        d.rectangle([x - 6, y0 + 8, x + 6, y1 - 6], fill=(30, 32, 36))
    d.polygon(quad, outline=(70, 46, 28)); d.line(quad + [quad[0]], fill=(70, 46, 28), width=16)
    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2 + 10)], fill=(70, 46, 28), width=12)
    im.save(BG / "warden_room.jpg", quality=90)
    (BG / "warden_room.json").write_text(json.dumps({"light": [700, 380]}))


if __name__ == "__main__":
    hostel_room(); warden_room(); print("ok")
