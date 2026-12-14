import sys, json
from PIL import Image, ImageDraw

m = json.load(open(sys.argv[1]))
for key, cfg in m.items():
    W, H = cfg["w"], cfg["h"]
    cols, rows = cfg["cols"], cfg["rows"]
    sheet = Image.new("RGB", (W * cols, H * rows), (225, 226, 230))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, path) in enumerate(cfg["tiles"]):
        im = Image.open(path).convert("RGB")
        gx, gy = (idx % cols) * W, (idx // cols) * H
        sheet.paste(im, (gx, gy))
        bw = min(W - 16, max(240, len(label) * 7 + 24))
        draw.rectangle([gx + 8, gy + 8, gx + 8 + bw, gy + 36], fill=(18, 18, 22))
        draw.text((gx + 16, gy + 15), label, fill=(255, 255, 255))
    sheet.save(cfg["out"])
    print("COMPOSITED:", cfg["out"])
