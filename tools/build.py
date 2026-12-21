"""サイトを生成する: 3 言語の index.html / sitemap.xml / 見出しの書体のサブセット。

  python tools/build.py        文は tools/content.py、見た目は style.css、画像は tools/import_assets.py
"""
import html, json, os, re, string, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import LANGS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get("GAME", os.path.expanduser("~/spell-grammer"))
BASE = "https://kn1111.github.io/big-mega-giga-fireball/"
BURGER = "https://kn1111.github.io/itadaki-burger/"
APP = "5786870"
MAIL = "nozworks2027@gmail.com"
LASTMOD = "2026-12-21"
FONTS = {"ja": ("zen_antique/ZenAntique-Regular.subset.ttf", "zen-antique"), "zh": ("zh/NotoSerifSC-SemiBold.subset.ttf", "noto-serif-sc")}
a = lambda s: html.escape(re.sub(r"<[^>]+>", " ", s), quote=True)


def render(L):
    r = "../" if L["dir"] else ""
    url = BASE + L["dir"]
    store = lambda c: "https://store.steampowered.com/app/%s/?l=%s&amp;utm_source=official_site&amp;utm_medium=web&amp;utm_campaign=site&amp;utm_content=%s-%s" % (APP, L["steam"], L["code"].lower(), c)
    og = BASE + "assets/og-%s.png" % L["art"]
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">\n' % (x["code"], BASE + x["dir"]) for x in LANGS) + '<link rel="alternate" hreflang="x-default" href="%sen/">' % BASE
    ld = json.dumps({"@context": "https://schema.org", "@type": "VideoGame", "name": L["name"],
                     "alternateName": sorted({x["name"] for x in LANGS} - {L["name"]}), "url": url, "image": og, "description": L["desc"],
                     "genre": ["Roguelike", "Deckbuilder"], "gamePlatform": "PC", "operatingSystem": "Windows 10 64-bit", "applicationCategory": "Game",
                     "inLanguage": [x["code"] for x in LANGS], "author": {"@type": "Organization", "name": "NoZworks"},
                     "publisher": {"@type": "Organization", "name": "NoZworks"}, "sameAs": ["https://store.steampowered.com/app/%s/" % APP]},
                    ensure_ascii=False, indent=2).replace("</", "<\\/")
    menu = "".join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % ((r + x["dir"]) or "./", x["code"], x["code"], ' aria-current="page"' if x is L else "", x["menu"]) for x in LANGS)
    sep = "" if L["code"] == "ja" else " "
    rows = []
    for k, words in enumerate(L["ladder"]):
        n = len(words)
        spans = sep.join('<span class="%s">%s</span>' % ("sh" if i == n - 1 else "at" if i == n - 2 else "mo", w) for i, w in enumerate(words))
        rows.append('        <li style="--k:%d">%s</li>' % (k, spans))
    feats = []
    for clip, h, t in L["features"]:
        f = "%sassets/clips/%s-%s" % (r, L["art"], clip)
        feats.append('''      <article class="feat">
        <video muted loop playsinline preload="none" width="1280" height="720" poster="%s.jpg" data-src="%s.mp4" aria-label="%s"></video>
        <div><h2>%s</h2><p>%s</p></div>
      </article>''' % (f, f, a(h.replace('|', '')), h.replace('|', '<wbr>'), t))
    shots = "\n".join('      <a href="%sassets/ss/%s-%d.webp"><img src="%sassets/ss/%s-%d-s.webp" width="800" height="450" loading="lazy" alt="%s"></a>' % (r, L["ss"], k, r, L["ss"], k, a(c)) for k, c in enumerate(L["shots"], 1))
    facts = "\n".join("      <dt>%s</dt><dd>%s</dd>" % f for f in L["facts"])
    return f'''<!doctype html>
<html lang="{L['code']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{a(L['title'])}</title>
<meta name="description" content="{a(L['desc'])}">
<link rel="canonical" href="{url}">
{alt}
<link rel="icon" type="image/png" sizes="32x32" href="{r}assets/icon-32.png">
<link rel="apple-touch-icon" href="{r}assets/icon-256.png">
<meta name="theme-color" content="#170c07">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{a(L['name'])}">
<meta property="og:title" content="{a(L['title'])}">
<meta property="og:description" content="{a(L['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:locale" content="{L['og_locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@NOZWORKS2027">
<script type="application/ld+json">
{ld}
</script>
<link rel="stylesheet" href="{r}style.css">
</head>
<body>
<a class="skip" href="#main">{L['skip']}</a>
<nav class="langs" aria-label="{L['lang']}">{menu}</nav>
<main id="main">
  <header class="hero">
    <h1><img src="{r}assets/logo-{L['art']}.png" width="{3304 if L['art'] == 'ja' else 2698}" height="{335 if L['art'] == 'ja' else 275}" alt="{a(L['name'])}"></h1>
    <div class="pitch">
      <p class="lead">{L['lead']}</p>
      <a class="btn" href="{store('hero')}">{L['wish']}</a>
      <p class="meta">{L['genre_line']}<br>{L['release']} / {L['platform']}</p>
    </div>
  </header>

  <section class="ladder">
    <h2>{L['ladder_h'].replace('|', '<wbr>')}</h2>
    <ol>
{chr(10).join(rows)}
    </ol>
    <p class="legend"><span class="mo">{L['legend'][0]}</span><span class="at">{L['legend'][1]}</span><span class="sh">{L['legend'][2]}</span></p>
    <p>{L['ladder_note']}</p>
  </section>

  <section class="trailer">
    <h2>{L['trailer_h']}</h2>
    <video controls playsinline preload="none" width="1280" height="720" poster="{r}assets/ss/{L['ss']}-1.webp" src="{r}assets/trailer-{L['art']}.mp4" aria-label="{L['trailer_h']}"></video>
  </section>

  <section class="feats">
    <button class="motion" type="button" data-pause="{L['pause']}" data-resume="{L['resume']}">{L['pause']}</button>
{chr(10).join(feats)}
    <div class="voice"><h2>{L['voice_h'].replace('|', '<wbr>')}</h2><p>{L['voice']}</p></div>
  </section>

  <section class="shots">
    <h2>{L['shots_h']}</h2>
    <div class="grid">
{shots}
    </div>
  </section>

  <section class="info">
    <h2>{L['info_h']}</h2>
    <dl>
{facts}
    </dl>
    <p>{L['stream']}</p>
  </section>

  <section class="last">
    <p>{L['cta']}</p>
    <a class="btn" href="{store('bottom')}">{L['wish']}</a>
  </section>
</main>

<footer>
  <div>
    <p class="maker"><img src="{r}assets/nozworks-gear.png" width="32" height="32" alt="">NoZworks</p>
    <p>{L['contact']}: <a href="mailto:{MAIL}">{MAIL}</a></p>
    <p>X: <a href="https://x.com/NOZWORKS2027">@NOZWORKS2027</a></p>
    <p>{L['other']}: <a href="{BURGER}{L['burger_dir']}">{L['burger']}</a></p>
  </div>
  <div>
    <p>&copy; 2026 NoZworks</p>
    <p>{L['trademark']}</p>
    <p>Zen Antique / Noto Serif SC (SIL OFL 1.1)</p>
  </div>
</footer>
<script src="{r}site.js"></script>
</body>
</html>
'''


def subset_fonts(pages):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    os.makedirs(os.path.join(ROOT, "fonts"), exist_ok=True)
    for key, (src, name) in FONTS.items():
        text = "".join(html.unescape(re.sub(r"<script.*?</script>|<[^>]+>", " ", p, flags=re.S)) for L, p in pages if (L["ss"] == "zh") == (key == "zh"))
        chars = {c for c in text + string.printable if not c.isspace()} | {" "}
        f = TTFont(os.path.join(GAME, "assets/fonts", src))
        missing = "".join(sorted(c for c in chars if ord(c) not in f.getBestCmap()))
        opts = subset.Options(); opts.flavor = "woff2"; opts.ignore_missing_glyphs = True
        s = subset.Subsetter(opts); s.populate(text="".join(chars)); s.subset(f)
        f.flavor = "woff2"; out = os.path.join(ROOT, "fonts", name + ".woff2"); f.save(out)
        print("font", name, os.path.getsize(out) // 1024, "KB 無い字:", ascii(missing))


pages = []
for L in LANGS:
    p = render(L)
    os.makedirs(os.path.join(ROOT, L["dir"]), exist_ok=True)
    open(os.path.join(ROOT, L["dir"], "index.html"), "w", encoding="utf-8", newline="\n").write(p)
    for m in re.findall(r'(?:src|href|poster|data-src)="((?:\.\./)?(?:assets/|style|site)[^"]+)"', p):
        if not os.path.exists(os.path.join(ROOT, L["dir"], m)):
            print("** ファイルが無い:", L["code"], m)
    pages.append((L, p))
links = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (x["code"], BASE + x["dir"]) for x in LANGS)
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "".join("  <url><loc>%s</loc>%s<lastmod>%s</lastmod></url>\n" % (BASE + x["dir"], links, LASTMOD) for x in LANGS) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w", newline="\n").write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
subset_fonts(pages)
