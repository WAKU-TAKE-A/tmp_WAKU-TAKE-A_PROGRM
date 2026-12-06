#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_site.py - WAKU-TAKE-A PROGRAM 一気通貫ビルド (v0.1)

本体 index_base.html から静的サイトを生成し、整形までを1本で行う。
Convert_C_hp.py の後継。Windows / Linux 両対応 (パスは引数で指定)。

手順:
  1. TiddlyWiki CLI で本体を読み込み、作業フォルダ (.tid 形式) に展開する
  2. 公開対象だけを静的ビルドする (作業用 tiddler はフィルタで除外)
  3. 整形: サブタイトル除去 / タイトル変換 (convert_title.csv) /
     GA4 + AdSense を全ページへ挿入 / index.html の専用処理
  4. 付帯ファイル (static.css, img/, favicon, ロゴ類) と
     再生成しない既存ページ (legacy_pages.txt) を出力へコピー
  5. 参照フォルダ (現行公開サイト) との差分レポートを出す

使い方:
  python build_site.py --source ../index_base.html --out ./hp_out \
      --reference <現行公開サイトのフォルダ> [--tw <tiddlywiki.js のパス>]

前提: Node.js と tiddlywiki パッケージ (npm install tiddlywiki@5.4.1)。
--tw を省略すると ./node_modules/tiddlywiki/tiddlywiki.js を探す。
"""
import argparse, csv, glob, json, os, re, shutil, subprocess, sys
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

GA4_ID = "G-RB0F8HLXSX"
ADSENSE_CLIENT = "ca-pub-6163695023100481"
SITE_URL = "https://waku-take-a.github.io"
DESCRIPTION = ("Tips of ImageJ, TiddlyWiki, and so on. Examples are ImageJ macros, "
               "ImageJ plugins using OpenCV, practices of TiddlyWiki.")
SUBTITLE_RE = re.compile(r'...Tips of ImageJ, TiddlyWiki, Programing and so on')

GA4_TAG = ('<!-- Google tag (gtag.js) -->'
           '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>'
           '<script>  window.dataLayer = window.dataLayer || [];  '
           'function gtag(){dataLayer.push(arguments);}  '
           "gtag('js', new Date());  gtag('config', '%s');</script>") % (GA4_ID, GA4_ID)
ADSENSE_TAG = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=%s" '
               'crossorigin="anonymous"></script>') % ADSENSE_CLIENT
HEAD_INSERT = GA4_TAG + ADSENSE_TAG

# 公開しない tiddler の条件 (タイトル基準)
EXCLUDE_PREFIXES = ("★★★", "TopThumbnail_")
EXCLUDE_SUFFIXES = ("のフッター",)
EXCLUDE_TITLES = {"GettingStarted", "IconGallery", "$:/StoryList"}

PUBLISH_FILTER = ("[!is[system]] -[prefix[★★★]] -[prefix[TopThumbnail_]] "
                  "-[suffix[のフッター]] -[[GettingStarted]] -[[IconGallery]]")
STATIC_BUILD = [
    "--render", "$:/core/templates/static.template.html", "static.html", "text/plain",
    "--render", PUBLISH_FILTER, "[encodeuricomponent[]addprefix[static/]addsuffix[.html]]",
    "text/plain", "$:/core/templates/static.tiddler.html",
    "--render", "$:/core/templates/static.template.css", "static/static.css", "text/plain",
]


def lp(path):
    """Windows の MAX_PATH (260文字) 制限を回避するため \\\\?\\ プレフィックスを付与する"""
    p = os.path.abspath(path)
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        return "\\\\?\\UNC\\" + p[2:] if p.startswith("\\\\") else "\\\\?\\" + p
    return p


def list_ext(folder, ext):
    return sorted(f for f in os.listdir(lp(folder)) if f.endswith(ext))


def run(cmd):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-2000:])
        sys.exit("command failed: %s" % cmd[0])
    return r


def find_tw(explicit):
    if explicit:
        return explicit
    for cand in ("node_modules/tiddlywiki/tiddlywiki.js",
                 os.path.join("..", "tw_cli_test", "node_modules", "tiddlywiki", "tiddlywiki.js")):
        if os.path.exists(cand):
            return cand
    sys.exit("tiddlywiki.js が見つかりません。--tw で指定してください")


def is_excluded(title):
    return (title.startswith(EXCLUDE_PREFIXES) or title.endswith(EXCLUDE_SUFFIXES)
            or title in EXCLUDE_TITLES)


def build_filter(tid_dir):
    """公開対象のフィルタ文字列を作る (.tid のタイトル一覧から除外分を引く)"""
    titles = []
    for name in list_ext(tid_dir, ".tid") + list_ext(tid_dir, ".md"):
        with open(os.path.join(lp(tid_dir), name), encoding="utf-8", errors="replace") as f:
            head = f.read(2048)
        m = re.search(r"^title:\s*(.+)$", head, re.M)
        if m:
            titles.append(m.group(1).strip())
    keep = [t for t in titles if not is_excluded(t)]
    excluded = [t for t in titles if is_excluded(t)]
    print("tiddlers: %d, publish: %d, excluded: %d" % (len(titles), len(keep), len(excluded)))
    return keep, excluded


def postprocess(folder, csv_path):
    """Convert_C_hp.py の整形を継承し、GA は GA4 に一本化する"""
    titles = {}
    if os.path.exists(lp(csv_path)):
        with open(lp(csv_path), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                titles[row["filename"]] = row["title"]
    changed = 0
    for name in list_ext(folder, ".html"):
        path = os.path.join(lp(folder), name)
        with open(path, encoding="utf-8") as f:
            s = f.read()
        orig = s
        s = SUBTITLE_RE.sub("", s)
        s = re.sub(re.compile("AsciiDoc_Sample終わり"),
                   '<div class="paragraph"><p><a href="%s/index.html">Homeへ</a><br>'
                   '<a href="%s/AsciiDoc.html">AsciiDocの記事Topへ</a><br>本ページはAsciiDocで作成しました。'
                   % (SITE_URL, SITE_URL), s)
        if name == "index.html":
            s = re.sub(
                r'<div class="tc-subtitle tc-clearfix">.*?</div>',
                '<div class="tc-subtitle tc-clearfix">Tips of ImageJ, TiddlyWiki, and so on</div>',
                s,
                count=1,
            )
            s = s.replace("<head>", '<head><link rel="alternate" hreflang="ja" href="%s" />'
                          '<meta name="description" content="%s" />' % (SITE_URL, DESCRIPTION), 1)
            s = re.sub(re.compile(r'<title>index: WAKU-TAKE-A  PROGRAM'),
                       '<title>Home: WAKU-TAKE-A PROGRAM -- ImageJ、TiddlyWiki、統計解析R、プログラミングなどの記事.', s)
            s = re.sub(re.compile(r'<h2 class="tc-title">index</h2>'),
                       '<h2 class="tc-title">WAKU-TAKE-A PROGRAM</h2>', s)
        # GA4 + AdSense を全ページへ (再実行しても二重に入らない)
        if GA4_ID not in s:
            s = s.replace("<head>", "<head>" + HEAD_INSERT, 1)
        # タイトル変換 (convert_title.csv)
        stem = name[:-5]  # .html を除く
        if stem in titles:
            s = re.sub(re.compile("<title>" + re.escape(stem)), "<title>" + titles[stem], s)
            s = re.sub(re.compile('<h2 class="tc-title">' + re.escape(stem)),
                       '<h2 class="tc-title">' + titles[stem], s)
        if s != orig:
            changed += 1
            with open(path, "w", encoding="utf-8") as f:
                f.write(s)
    print("postprocessed files changed: %d" % changed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="本体 index_base.html")
    ap.add_argument("--out", required=True, help="出力フォルダ")
    ap.add_argument("--reference", help="現行公開サイトのフォルダ (差分レポート用)")
    ap.add_argument("--tw", help="tiddlywiki.js のパス")
    ap.add_argument("--work", default=".build_work", help="作業フォルダ")
    ap.add_argument("--assets-from", help="img/ や static.css のコピー元 (本体と同じフォルダ)")
    args = ap.parse_args()

    tw = find_tw(args.tw)
    work = args.work
    wiki = os.path.join(work, "wiki")
    if os.path.exists(lp(work)):
        shutil.rmtree(lp(work))
    os.makedirs(lp(work))

    # 1) 本体 -> フォルダ形式
    run(["node", tw, "--load", os.path.abspath(args.source), "--savewikifolder", os.path.abspath(wiki)])
    tid_dir = os.path.join(wiki, "tiddlers")
    keep, excluded = build_filter(tid_dir)

    # 2) 静的ビルド (公開対象のみをフィルタで描画する。
    #    フッター等の部品 tiddler は除外しても描画時に参照されるため、
    #    wiki からは取り除かず、描画フィルタで選別する)
    info_path = lp(os.path.join(wiki, "tiddlywiki.info"))
    with open(info_path, encoding="utf-8") as f:
        info = json.load(f)
    info["build"] = {"static": STATIC_BUILD}
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=4)
    run(["node", tw, os.path.abspath(wiki), "--build", "static"])
    static_dir = os.path.join(wiki, "output", "static")

    # 3) 出力フォルダへ集約
    out = args.out
    if os.path.exists(lp(out)):
        shutil.rmtree(lp(out))
    os.makedirs(lp(out))
    for name in list_ext(static_dir, ".html"):
        shutil.copy2(os.path.join(lp(static_dir), name), os.path.join(lp(out), name))
    css = lp(os.path.join(wiki, "output", "static", "static.css"))
    if os.path.exists(css):
        shutil.copy2(css, os.path.join(lp(out), "static.css"))
    src_dir = args.assets_from or os.path.dirname(os.path.abspath(args.source))
    for item in ("img", "favicon.ico", "static.css"):
        p = lp(os.path.join(src_dir, item))
        dst = os.path.join(lp(out), item)
        if os.path.isdir(p):
            shutil.copytree(p, dst)
        elif os.path.exists(p):
            shutil.copy2(p, dst)
    for logo in glob.glob(os.path.join(src_dir, "logo_*")) + glob.glob(os.path.join(src_dir, "*.gif")):
        shutil.copy2(lp(logo), os.path.join(lp(out), os.path.basename(logo)))
    # 再生成しない既存ページ (AsciiDoc サンプルはそのまま引き継ぐ。2026-12-05 決定)
    for sample in glob.glob(os.path.join(src_dir, "AsciiDoc_Sample_*.html")):
        shutil.copy2(lp(sample), os.path.join(lp(out), os.path.basename(sample)))

    # 4) 整形
    etc_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(etc_dir, "convert_title.csv")
    postprocess(out, csv_path)

    # 5) リダイレクトページ生成 (AdSense / GA4 は挿入しない)
    content_pages = list_ext(out, ".html")
    redirects_csv = os.path.join(etc_dir, "redirects.csv")
    redirects_count = generate_redirects(out, redirects_csv)

    # 5b) sitemap.xml 生成 (本体ページのみ。リダイレクトは含めない)
    generate_sitemap(out, content_pages)

    # 6) 差分レポート
    pages = list_ext(out, ".html")
    print("output pages: %d (+ %d redirects = %d)" % (len(content_pages), redirects_count, len(pages)))
    if args.reference:
        ref = list_ext(args.reference, ".html")
        print("reference pages: %d" % len(ref))
        print("only in output (new):", [p for p in pages if p not in ref])
        print("only in reference (not regenerated):", [p for p in ref if p not in pages])
        diff = []
        for p in pages:
            rp = os.path.join(lp(args.reference), p)
            if os.path.exists(rp):
                with open(rp, encoding="utf-8", errors="replace") as f1:
                    a = f1.read()
                with open(os.path.join(lp(out), p), encoding="utf-8", errors="replace") as f2:
                    b = f2.read()
                if a != b:
                    diff.append(p)
        print("pages differing from reference: %d / %d" % (len(diff), len(pages)))


REDIRECT_TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8" />
<meta http-equiv="refresh" content="0; url={new}" />
<link rel="canonical" href="{site_url}/{new}" />
<title>ページ移動のお知らせ</title>
<script>location.replace("{new}");</script>
</head>
<body>
<p>このページは移動しました。<a href="{new}">新しいページへ移動</a></p>
</body>
</html>
"""


def generate_redirects(out_dir, redirects_csv):
    """redirects.csv から軽量リダイレクト HTML を生成する (AdSense/GA4 は入れない)"""
    if not os.path.exists(lp(redirects_csv)):
        return 0
    count = 0
    with open(lp(redirects_csv), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            old_fn = row["old_filename"].strip()
            new_fn = row["new_filename"].strip()
            if not old_fn or not new_fn:
                continue
            dst = os.path.join(lp(out_dir), old_fn)
            if os.path.exists(dst):
                sys.exit("redirect target collides with generated page: %s" % old_fn)
            html_str = REDIRECT_TEMPLATE.format(new=new_fn, site_url=SITE_URL)
            with open(dst, "w", encoding="utf-8") as out_f:
                out_f.write(html_str)
            count += 1
    print("redirects generated: %d" % count)
    return count


def generate_sitemap(out_dir, content_pages):
    """本体 HTML 一覧から sitemap.xml を生成する (リダイレクトは含めない)"""
    lastmod = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00")
    urls = [SITE_URL + "/"] + [
        f"{SITE_URL}/{p}" for p in sorted([p for p in content_pages if p != "index.html"], key=lambda s: s.lower())
    ]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{escape(u)}</loc>")
        lines.append(f"    <lastmod>{lastmod}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    lines.append("")
    dst = os.path.join(lp(out_dir), "sitemap.xml")
    with open(dst, "w", encoding="utf-8", newline="\n") as out_f:
        out_f.write("\n".join(lines))
    print("sitemap.xml generated: %d urls" % len(urls))
    return len(urls)


if __name__ == "__main__":
    main()
