"""画像と動画をゲームのリポジトリから取り込む。

  python tools/import_assets.py            # 無いものだけ
  python tools/import_assets.py --force    # 全部作り直す (ストアの素材を撮り直したら)

元はストアに上げた版: build/store/final_<言語>/ (スクショ)、build/store/clips_<言語>/ (動く絵)、
build/steam/capsules/ (キービジュアル・OGP)、build/logo_<言語>.png、build/trailer*/trailer_grow_<言語>.mp4。
ゲームの場所は環境変数 GAME (既定 ~/spell-grammer)。
"""
import glob, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
GAME = os.environ.get("GAME", os.path.expanduser("~/spell-grammer"))
BRAND = os.path.expanduser("~/nozworks-brand/png")
FORCE = "--force" in sys.argv
jobs = []


def want(name, fn):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if FORCE or not os.path.exists(p):
        jobs.append((name, lambda: fn(p)))


def img(src, size=None, crop=None, trim=False, resample=Image.LANCZOS, **save):
    def go(p):
        im = Image.open(os.path.join(GAME, src) if not os.path.isabs(src) else src)
        im = im.convert("RGBA") if im.mode in ("RGBA", "P", "LA") else im.convert("RGB")
        if trim:
            im = im.crop(im.getchannel("A").getbbox())
        if crop:
            im = im.crop(crop)
        if size:
            w, h = size
            im = im.resize((w, h or round(im.height * w / im.width)), resample)
        if p.endswith(".jpg"):
            im = im.convert("RGB")
        im.save(p, **save)
    return go


def copy(src):
    return lambda p: shutil.copyfile(os.path.join(GAME, src), p)


def trailer(src):
    def go(p):
        import imageio_ffmpeg
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", os.path.join(GAME, src), "-vf", "scale=1280:-2",
                        "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                        "-movflags", "+faststart", p], check=True)
    return go


caps = "build/steam/capsules/"
want("hero.jpg", img(caps + "library_hero_.png", (2560, None), quality=86, optimize=True, progressive=True))
want("hero-m.jpg", img(caps + "library_hero_.png", (1280, None), quality=84, optimize=True, progressive=True))
want("og-ja.png", copy(caps + "header_capsule_japanese.png"))
want("og-en.png", copy(caps + "header_capsule.png"))
want("logo-ja.png", img("build/logo_ja.png", trim=True))
want("logo-en.png", img("build/logo_en.png", trim=True))
want("icon-256.png", copy("assets/app_icon.png"))
want("icon-32.png", img("assets/app_icon.png", (32, 32), resample=Image.BOX))
want("nozworks-gear.png", lambda p: shutil.copyfile(os.path.join(BRAND, "nozworks_gear_128.png"), p))
for lang in ("ja", "en", "zh"):
    for k, f in enumerate(sorted(glob.glob(os.path.join(GAME, "build/store/final_%s/*.png" % lang))), 1):
        want("ss/%s-%d.webp" % (lang, k), img(f, quality=90, method=6))
        want("ss/%s-%d-s.webp" % (lang, k), img(f, (800, None), quality=86, method=6))
for lang in ("ja", "en"):
    for f in sorted(glob.glob(os.path.join(GAME, "build/store/clips_%s/*.mp4" % lang))):
        n = os.path.basename(f)[:-4]
        want("clips/%s-%s.mp4" % (lang, n), copy(f))
        want("clips/%s-%s.jpg" % (lang, n), copy(f[:-4] + ".jpg"))
want("trailer-ja.mp4", trailer("build/trailer/trailer_grow_ja.mp4"))
want("trailer-en.mp4", trailer("build/trailer_en/trailer_grow_en.mp4"))

with ThreadPoolExecutor(8) as ex:
    list(ex.map(lambda j: j[1](), jobs))
print("取り込み %d 個" % len(jobs))
