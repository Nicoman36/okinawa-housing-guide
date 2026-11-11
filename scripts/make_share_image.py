#!/usr/bin/env python3
"""Renders templates/assets/share.png and share-ja.png (1200x630 link previews) from config.json.
Needs Playwright with Chromium (not used by the GitHub build). Re-run after renaming the site:
    python3 scripts/make_share_image.py"""
import csv, json, html
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
rows = list(csv.DictReader(open(ROOT / "data/locations.csv", encoding="utf-8-sig")))
n_ag = sum(1 for r in rows if r["kind"] == "agency" and r["status"] != "closed")
FONTS = (ROOT / "templates/assets/fonts").as_uri()
e = html.escape

def card(lang):
    ja = lang == "ja"
    name = CFG["site_name_ja"] if ja else CFG["site_name"]
    sub = CFG["site_name"] if ja else CFG["site_name_ja"]
    line = (f"{n_ag}社の不動産会社を、基地からの距離・言語・サービスで検索。入居・家賃・OHAのガイドも。" if ja
            else f"{n_ag} rental agencies, searchable by distance from your base, plus move-in, rent and OHA guides.")
    tags = (["米軍関係者・外国人向け", "英語・日本語", "確認日つき"] if ja else ["For SOFA members and newcomers", "English and Japanese", "Every listing dated"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:B;src:url("{FONTS}/bricolage-grotesque-latin-wght-normal.woff2");font-weight:200 800}}
@font-face{{font-family:I;src:url("{FONTS}/instrument-sans-latin-wght-normal.woff2");font-weight:400 700}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#f4f6f9;font-family:I,"Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#0c1b2e;position:relative;overflow:hidden}}
.plan{{position:absolute;right:-60px;top:-40px;width:560px;height:710px}}
.wrap{{position:absolute;left:72px;top:64px;right:470px;bottom:56px;display:flex;flex-direction:column}}
.mark{{width:76px;height:76px;border-radius:18px;background:#0f4fe0;display:grid;place-items:center}}
h1{{word-break:keep-all;line-break:strict;font-family:B,"Noto Sans CJK JP",sans-serif;font-weight:720;font-size:{56 if ja else 66}px;line-height:1.02;letter-spacing:-.02em;margin-top:34px}}
.sub{{font-size:24px;color:#4b5a70;margin-top:14px}}
p{{font-size:25px;line-height:1.38;margin-top:22px;color:#22344d}}
.tags{{padding-top:20px}}
.tags{{margin-top:auto;display:flex;gap:10px;flex-wrap:wrap}}
.tags span{{font-size:20px;font-weight:600;padding:8px 14px;border-radius:99px;background:#e7eeff;color:#0a3cb5}}
</style></head><body>
<svg class="plan" viewBox="0 0 560 710" fill="none" stroke="#0f4fe0" stroke-width="3">
 <rect x="40" y="60" width="480" height="600" rx="6" stroke-opacity=".25" fill="#fff"/>
 <path d="M40 330h230v330M270 330V60M270 470h250" stroke-opacity=".25"/>
 <path d="M110 330a160 160 0 0 1 160-160" stroke-dasharray="6 9" stroke-opacity=".6"/>
 <path d="M520 470a120 120 0 0 0-120 120" stroke-dasharray="6 9" stroke-opacity=".6"/>
 <circle cx="395" cy="215" r="18" fill="#0f4fe0" stroke="#fff" stroke-width="5"/>
 <circle cx="150" cy="520" r="12" fill="#b9770e" stroke="#fff" stroke-width="4"/>
 <circle cx="420" cy="580" r="12" fill="#b9770e" stroke="#fff" stroke-width="4"/>
</svg>
<div class="wrap"><div class="mark"><svg width="44" height="44" viewBox="0 0 32 32"><path d="M10 9v14h13" fill="none" stroke="white" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><path d="M10 9a14 14 0 0 1 13 14" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="2 3.5"/></svg></div>
<h1>{e(name)}</h1><div class="sub">{e(sub)}</div><p>{e(line)}</p>
<div class="tags">{"".join(f"<span>{e(t)}</span>" for t in tags)}</div></div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for lang, out in (("en", "share.png"), ("ja", "share-ja.png")):
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        tmp = ROOT / "templates/assets" / f".share-{lang}.html"
        tmp.write_text(card(lang), encoding="utf-8")
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(600)
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(ROOT / "templates/assets" / out))
        tmp.unlink(); print("wrote", out)
    b.close()
