"""X のヘッダー 1500x500。左下はアイコンが重なるので、絵の左を鏡写しで延ばして術者を右へ逃がす。題名は日本語と英語。

  python tools/x_header.py   -> build/x_header_1500x500.png (git には入れない)
"""
import os
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get("GAME", os.path.expanduser("~/spell-grammer"))
im = Image.open(os.path.join(GAME, "build/steam/capsules/library_hero_.png")).convert("RGB")
PAD = 480
left = ImageOps.mirror(im.crop((0, 0, PAD, im.height)))
wide = Image.new("RGB", (im.width + PAD, im.height)); wide.paste(left, (0, 0)); wide.paste(im, (PAD, 0))
# 元の絵の左端にある青い点 (絵の切れ端) が、鏡写しで継ぎ目の真ん中に出る。隣の床で塗りつぶす
wide.paste(wide.crop((PAD + 24, 1120, PAD + 72, im.height)), (PAD - 24, 1120))
x = 60
out = wide.crop((x, 0, x + im.height * 3, im.height)).resize((1500, 500), Image.LANCZOS).convert("RGBA")
for name, w, y in (("logo-ja.png", 900, 34), ("logo-en.png", 520, 136)):
    lg = Image.open(os.path.join(ROOT, "assets", name)); lg = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
    sh = Image.new("RGBA", lg.size, (20, 8, 4, 255)); sh.putalpha(lg.getchannel("A"))
    for dx in range(-3, 4):
        for dy in range(-3, 5):
            out.alpha_composite(sh, (90 + dx, y + dy))
    out.alpha_composite(lg, (90, y))
os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
out.convert("RGB").save(os.path.join(ROOT, "build", "x_header_1500x500.png"))
