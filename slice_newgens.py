import glob
import os
from PIL import Image

OUT_DIR = "assets/newgens"
os.makedirs(OUT_DIR, exist_ok=True)

grids = sorted(
    f for f in glob.glob(os.path.join(OUT_DIR, "grid_*.*"))
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
)

idx = 1
for path in grids:
    img = Image.open(path).convert("RGB")
    w, h = img.size
    cw, ch = w / 4, h / 4
    for r in range(4):
        for c in range(4):
            if idx > 50:
                break
            # Pequeno corte interno de 2% para eliminar qualquer linha de emenda
            pad_x, pad_y = cw * 0.02, ch * 0.02
            box = (
                int(c * cw + pad_x),
                int(r * ch + pad_y),
                int((c + 1) * cw - pad_x),
                int((r + 1) * ch - pad_y),
            )
            face = img.crop(box).resize((256, 256), Image.LANCZOS)
            face.save(os.path.join(OUT_DIR, f"ng_{idx}.png"), "PNG", optimize=True)
            idx += 1
    os.remove(path)

print(f"Gerados {idx - 1} rostos de newgens em {OUT_DIR}!")
