"""
build_glyph_shapes.py — Extract crisp vector polygon + hole contours from studio TTF fonts
for genuine Three.js 0.187 ExtrudeGeometry beveled 3D typography in V21!
"""
import os, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FONT_ARCHIVO = r"D:\Video Experiment\Video-Flow\pipeline-templates\fonts\ArchivoBlack.ttf"
FONT_ANTON   = r"D:\Video Experiment\Video-Flow\pipeline-templates\fonts\Anton.ttf"
OUT_JSON     = r"D:\Video Experiment\ae_clone_21_23\props3d\glyph_shapes.json"

WORDS = [
    ("OPTIMUM",   FONT_ARCHIVO, 220),
    ("RIVER",     FONT_ARCHIVO, 230),
    ("DRIED UP",  FONT_ARCHIVO, 200),
    ("YOU",       FONT_ARCHIVO, 240),
    ("CAME",      FONT_ARCHIVO, 230),
    ("TO",        FONT_ARCHIVO, 260),
    ("RAIN",      FONT_ARCHIVO, 230),
    ("ON A",      FONT_ARCHIVO, 230),
    ("SYMPHONY",  FONT_ANTON,   250),
    ("WHEN",      FONT_ARCHIVO, 230),
    ("I WAS",     FONT_ARCHIVO, 220),
    ("SO",        FONT_ARCHIVO, 250),
    ("HEAVY",     FONT_ARCHIVO, 230),
]

def extract_word_shapes(text, font_path, px_size):
    font = ImageFont.truetype(font_path, px_size)
    # Measure bbox generously
    tmp = Image.new("L", (2400, 600), 0)
    dr = ImageDraw.Draw(tmp)
    bbox = dr.textbbox((100, 100), text, font=font)
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    cw, ch = bw + 80, bh + 80
    img = Image.new("L", (cw, ch), 0)
    dr = ImageDraw.Draw(img)
    dr.text((40 - bbox[0], 40 - bbox[1]), text, font=font, fill=255)
    mask = (np.array(img) > 127).astype(np.uint8) * 255

    contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hier is None:
        return {"w": 1.0, "h": 1.0, "shapes": []}
    hier = hier[0]

    # Normalize coordinates to centered unit height (~1.0 tall, Y-up for Three.js!)
    scale = 1.0 / max(1.0, float(bh))
    cx = (40 + bw * 0.5)
    cy = (40 + bh * 0.5)

    def poly_to_pts(cnt):
        eps = 0.0022 * cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, eps, True)
        pts = []
        for p in approx[:, 0, :]:
            x = round((float(p[0]) - cx) * scale, 4)
            y = round((cy - float(p[1])) * scale, 4)  # flip Y for Three.js Y-up
            pts.append([x, y])
        return pts

    shapes = []
    for idx, h_info in enumerate(hier):
        parent = int(h_info[3])
        if parent != -1:
            continue
        outer = poly_to_pts(contours[idx])
        if len(outer) < 3:
            continue
        holes = []
        child = int(h_info[2])
        while child != -1:
            hp = poly_to_pts(contours[child])
            if len(hp) >= 3:
                holes.append(hp)
            child = int(hier[child][0])
        shapes.append({"outer": outer, "holes": holes})

    return {"w": round(bw * scale, 4), "h": round(bh * scale, 4), "shapes": shapes}

os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
out = {}
for word, fp, sz in WORDS:
    out[word] = extract_word_shapes(word, fp, sz)
    print(f"Word '{word}': w={out[word]['w']:.2f} shapes={len(out[word]['shapes'])}")

with open(OUT_JSON, "w") as f:
    json.dump(out, f)
print("SAVED:", OUT_JSON, f"({os.path.getsize(OUT_JSON)//1024} KB)")
