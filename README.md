# ビッグメガギガファイアボール 公式サイト

BIG MEGA GIGA FIREBALL (Steam App 5786870) の紹介ページ。日本語 `/`、英語 `/en/`、簡体字中国語 `/zh-hans/`。
main 直下を GitHub Pages が配信する。ゲーム本体のリポジトリとは別の公開リポジトリ。

## 更新のしかた

`index.html`・`sitemap.xml`・`fonts/*.woff2` は生成物なので直接いじらない。

1. 文: `tools/content.py` (Steam のストアの文と揃える)
2. 見た目: `style.css`、骨組みは `tools/build.py` の `render()`
3. `python tools/build.py` → commit → push

ストアの素材を撮り直したら `python tools/import_assets.py --force` → `build.py`。
X のヘッダーは `python tools/x_header.py` (出力は `build/`、git には入れない)。

書体: Zen Antique / Noto Serif SC (SIL OFL 1.1、ライセンスは `fonts/`)。
