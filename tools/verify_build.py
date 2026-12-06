#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_build.py - WAKU-TAKE-A PROGRAM ビルド出力 (hp_out/) 検証ツール

AGENT_MANUAL.md「ビルド後の検証 (必須)」の 1〜7 を自動検証し、
あわせて tc-tiddlylink-missing やローカル画像欠損などの品質チェックを行う。
Python 3 標準ライブラリのみを使用。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "hp_out"
DEFAULT_REDIRECTS = REPO_ROOT / "etc" / "redirects.csv"
DEFAULT_SOURCE = REPO_ROOT / "index_base.html"

GA4_ID = "G-RB0F8HLXSX"
GA4_MARKER = "<!-- Google tag (gtag.js) -->"
UA_ID = "UA-80755908-2"
SITE_URL = "https://waku-take-a.github.io"
ASCIIDOC_SAMPLES = [f"AsciiDoc_Sample_{i:03d}.html" for i in range(3, 8)]

EXCLUDE_PREFIXES = ("★★★", "TopThumbnail_")
EXCLUDE_SUFFIXES = ("のフッター",)
EXCLUDE_TITLES = {"GettingStarted", "IconGallery", "$:/StoryList"}

IMG_SRC_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.I)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
STORE_RE = re.compile(
    r'<script\b[^>]*class="tiddlywiki-tiddler-store"[^>]*>(.*?)</script>',
    re.S,
)


def lp(path: str | Path) -> str:
    """Windows の MAX_PATH (260文字) 制限を回避するため \\\\?\\ プレフィックスを付与する"""
    p = os.path.abspath(str(path))
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        return "\\\\?\\UNC\\" + p[2:] if p.startswith("\\\\") else "\\\\?\\" + p
    return p


def encode_uri_component(s: str) -> str:
    return urllib.parse.quote(s, safe="-_.!~*'()")


def is_excluded(title: str) -> bool:
    return (
        title.startswith(EXCLUDE_PREFIXES)
        or title.endswith(EXCLUDE_SUFFIXES)
        or title in EXCLUDE_TITLES
    )


def parse_tags(tag_str: str | None) -> list[str]:
    if not tag_str:
        return []
    return [m[0] or m[1] for m in re.findall(r"\[\[([^\]]+)\]\]|(\S+)", tag_str)]


def load_redirects(csv_path: Path) -> list[str]:
    if not os.path.isfile(lp(csv_path)):
        raise FileNotFoundError(f"redirects.csv が見つかりません: {csv_path}")
    out: list[str] = []
    with open(lp(csv_path), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fn = (row.get("old_filename") or "").strip()
            if fn:
                out.append(fn)
    return out


def load_source_tiddlers(source_path: Path) -> list[dict]:
    with open(lp(source_path), encoding="utf-8") as f:
        html_text = f.read()
    m = STORE_RE.search(html_text)
    if not m:
        raise ValueError(f"tiddlywiki-tiddler-store が見つかりません: {source_path}")
    return json.loads(m.group(1))


def main() -> None:
    ap = argparse.ArgumentParser(
        description="WAKU-TAKE-A PROGRAM ビルド出力 (hp_out/) 検証ツール"
    )
    ap.add_argument("--out", default=str(DEFAULT_OUT), help=f"出力フォルダ (既定: {DEFAULT_OUT})")
    ap.add_argument(
        "--redirects",
        default=str(DEFAULT_REDIRECTS),
        help=f"redirects.csv のパス (既定: {DEFAULT_REDIRECTS})",
    )
    ap.add_argument(
        "--source",
        default=str(DEFAULT_SOURCE),
        help=f"本体 index_base.html のパス (既定: {DEFAULT_SOURCE})",
    )
    ap.add_argument(
        "--tag",
        action="append",
        help="品質チェック対象を指定タグの公開ページに絞る (複数指定は AND)",
    )
    ap.add_argument(
        "--strict",
        action="store_true",
        help="tc-tiddlylink-missing やローカル画像欠損も FAIL (終了コード 1) にする",
    )
    ap.add_argument("--json", action="store_true", help="JSON 形式で出力")
    args = ap.parse_args()

    out_dir = Path(args.out)
    redirects_csv = Path(args.redirects)
    source_path = Path(args.source)

    if not os.path.isdir(lp(out_dir)):
        print(f"ERROR: 出力フォルダが見つかりません: {out_dir}", file=sys.stderr)
        sys.exit(1)

    redirect_list = load_redirects(redirects_csv)
    redirect_set = set(redirect_list)

    all_htmls = sorted(
        f for f in os.listdir(lp(out_dir)) if f.lower().endswith(".html")
    )
    all_html_set = set(all_htmls)

    missing_redirects = [fn for fn in redirect_list if fn not in all_html_set]
    present_redirects = [fn for fn in all_htmls if fn in redirect_set]
    content_pages = [fn for fn in all_htmls if fn not in redirect_set]

    # Check 1: ページ数集計・整合
    expected_from_source: int | None = None
    source_tiddlers: list[dict] = []
    if os.path.isfile(lp(source_path)):
        source_tiddlers = load_source_tiddlers(source_path)
        pub_tiddlers = [
            t
            for t in source_tiddlers
            if not t.get("title", "").startswith("$:/") and not is_excluded(t.get("title", ""))
        ]
        asciidoc_count = sum(1 for s in ASCIIDOC_SAMPLES if s in all_html_set)
        expected_from_source = len(pub_tiddlers) + asciidoc_count

    count_ok = (
        len(content_pages) > 0
        and len(missing_redirects) == 0
        and len(content_pages) + len(present_redirects) == len(all_htmls)
        and (expected_from_source is None or len(content_pages) == expected_from_source)
    )

    # Check 2 & 3: GA4 / UA / AdSense 検査
    ga4_bad: list[dict] = []
    ua_found: list[str] = []
    for fn in content_pages:
        with open(lp(out_dir / fn), encoding="utf-8", errors="replace") as f:
            html_str = f.read()
        marker_cnt = html_str.count(GA4_MARKER)
        has_id = GA4_ID in html_str
        if marker_cnt != 1 or not has_id:
            ga4_bad.append({"file": fn, "marker_count": marker_cnt, "has_ga4_id": has_id})
        if UA_ID in html_str:
            ua_found.append(fn)

    redirect_leaked_tags: list[str] = []
    for fn in present_redirects:
        with open(lp(out_dir / fn), encoding="utf-8", errors="replace") as f:
            html_str = f.read()
        if "gtag.js" in html_str or GA4_ID in html_str or "adsbygoogle" in html_str:
            redirect_leaked_tags.append(fn)

    # Check 4: 除外ページ漏洩検査
    excluded_leaks: list[str] = []
    for fn in all_htmls:
        stem = fn[:-5] if fn.lower().endswith(".html") else fn
        unquoted = urllib.parse.unquote(stem)
        if is_excluded(unquoted) or is_excluded(stem):
            excluded_leaks.append(fn)

    # Check 5: AsciiDoc_Sample_003〜007.html
    missing_samples = [s for s in ASCIIDOC_SAMPLES if s not in all_html_set]

    # Check 6: index.html タイトル
    index_title = ""
    index_title_ok = False
    if "index.html" in all_html_set:
        with open(lp(out_dir / "index.html"), encoding="utf-8", errors="replace") as f:
            idx_html = f.read(16384)
        tm = TITLE_RE.search(idx_html)
        if tm:
            index_title = tm.group(1).strip()
            index_title_ok = index_title.startswith("Home: WAKU-TAKE-A PROGRAM --")

    # Check 7: sitemap.xml 検証
    sitemap_path = out_dir / "sitemap.xml"
    sitemap_ok = False
    sitemap_count = 0
    sitemap_errors: list[str] = []
    if not os.path.isfile(lp(sitemap_path)):
        sitemap_errors.append("sitemap.xml が存在しません")
    else:
        try:
            tree = ET.parse(lp(sitemap_path))
            root = tree.getroot()
            locs = [el.text or "" for el in root.iter() if el.tag.endswith("loc")]
            sitemap_count = len(locs)
            expected_urls = {SITE_URL + "/"} | {
                f"{SITE_URL}/{fn}" for fn in content_pages if fn != "index.html"
            }
            loc_set = set(locs)
            if len(locs) != len(content_pages):
                sitemap_errors.append(
                    f"URL 件数不一致: sitemap={len(locs)}, content_pages={len(content_pages)}"
                )
            redirect_in_sitemap = [
                u for u in locs if u.rsplit("/", 1)[-1] in redirect_set
            ]
            if redirect_in_sitemap:
                sitemap_errors.append(
                    f"リダイレクト URL が含まれています: {len(redirect_in_sitemap)} 件"
                )
            missing_in_sitemap = sorted(expected_urls - loc_set)
            extra_in_sitemap = sorted(loc_set - expected_urls)
            if missing_in_sitemap:
                sitemap_errors.append(f"sitemap 欠落 URL: {missing_in_sitemap[:5]}")
            if extra_in_sitemap:
                sitemap_errors.append(f"sitemap 余剰 URL: {extra_in_sitemap[:5]}")
            sitemap_ok = not sitemap_errors
        except ET.ParseError as e:
            sitemap_errors.append(f"XML パースエラー: {e}")

    # Check 8: レンダリング品質チェック (tc-tiddlylink-missing / ローカル画像欠損)
    quality_targets = list(content_pages)
    missing_tag_pages: list[str] = []
    if args.tag:
        if not source_tiddlers:
            print(f"ERROR: --tag 絞り込みには {source_path} が必要です", file=sys.stderr)
            sys.exit(1)
        filtered = [
            t
            for t in source_tiddlers
            if not t.get("title", "").startswith("$:/")
            and not is_excluded(t.get("title", ""))
            and all(req in set(parse_tags(t.get("tags", ""))) for req in args.tag)
        ]
        target_files = [encode_uri_component(t["title"]) + ".html" for t in filtered]
        missing_tag_pages = [fn for fn in target_files if fn not in all_html_set]
        quality_targets = [fn for fn in target_files if fn in all_html_set]

    missing_link_pages: list[dict] = []
    missing_img_refs: list[dict] = []
    for fn in quality_targets:
        with open(lp(out_dir / fn), encoding="utf-8", errors="replace") as f:
            html_str = f.read()
        cnt = html_str.count("tc-tiddlylink-missing")
        if cnt > 0:
            missing_link_pages.append({"file": fn, "count": cnt})
        for raw_src in IMG_SRC_RE.findall(html_str):
            src = raw_src.strip()
            if not src or src.startswith(("http://", "https://", "data:", "//")):
                continue
            rel = src.split("#", 1)[0].split("?", 1)[0]
            while rel.startswith("./"):
                rel = rel[2:]
            rel = rel.lstrip("/")
            if not rel or not os.path.isfile(lp(out_dir / rel)):
                missing_img_refs.append({"file": fn, "src": raw_src})

    checks = {
        "page_counts": {
            "pass": count_ok,
            "content_pages": len(content_pages),
            "redirects": len(present_redirects),
            "redirects_expected": len(redirect_list),
            "total_html": len(all_htmls),
            "expected_from_source": expected_from_source,
            "missing_redirects": missing_redirects,
        },
        "ga4_and_no_ua": {
            "pass": (len(ga4_bad) == 0 and len(ua_found) == 0),
            "ga4_bad": ga4_bad,
            "ua_found": ua_found,
        },
        "redirects_clean": {
            "pass": len(redirect_leaked_tags) == 0,
            "leaked_files": redirect_leaked_tags,
        },
        "no_excluded_leaks": {
            "pass": len(excluded_leaks) == 0,
            "leaked_files": excluded_leaks,
        },
        "asciidoc_samples": {
            "pass": len(missing_samples) == 0,
            "missing": missing_samples,
        },
        "index_title": {
            "pass": index_title_ok,
            "title": index_title,
        },
        "sitemap": {
            "pass": sitemap_ok,
            "url_count": sitemap_count,
            "errors": sitemap_errors,
        },
        "quality": {
            "strict": args.strict,
            "tag_filter": args.tag or [],
            "checked_pages": len(quality_targets),
            "missing_tag_pages": missing_tag_pages,
            "tc_tiddlylink_missing": missing_link_pages,
            "missing_local_images": missing_img_refs,
            "pass": (
                len(missing_tag_pages) == 0
                and len(missing_link_pages) == 0
                and len(missing_img_refs) == 0
            ),
        },
    }

    mandatory_ok = all(
        checks[k]["pass"]
        for k in (
            "page_counts",
            "ga4_and_no_ua",
            "redirects_clean",
            "no_excluded_leaks",
            "asciidoc_samples",
            "index_title",
            "sitemap",
        )
    )
    overall_ok = mandatory_ok and (checks["quality"]["pass"] if args.strict else True)

    if args.json:
        print(
            json.dumps(
                {"overall_pass": overall_ok, "mandatory_pass": mandatory_ok, "checks": checks},
                ensure_ascii=False,
                indent=2,
            )
        )
        sys.exit(0 if overall_ok else 1)

    def mark(ok: bool, warn_only: bool = False) -> str:
        if ok:
            return "PASS"
        return "WARN" if warn_only else "FAIL"

    c1 = checks["page_counts"]
    src_note = (
        f", expected_from_source={c1['expected_from_source']}"
        if c1["expected_from_source"] is not None
        else ""
    )
    print(
        f"[{mark(c1['pass'])}] 1. ページ数: 本体 {c1['content_pages']} + "
        f"リダイレクト {c1['redirects']}/{c1['redirects_expected']} = 計 {c1['total_html']}{src_note}"
    )
    if c1["missing_redirects"]:
        print(f"       欠損リダイレクト: {c1['missing_redirects'][:10]}")

    c2 = checks["ga4_and_no_ua"]
    print(
        f"[{mark(c2['pass'])}] 2. GA4/UA 検査: GA4 不正={len(c2['ga4_bad'])}, UA 残存={len(c2['ua_found'])}"
    )
    if c2["ga4_bad"]:
        print(f"       GA4 不正例: {c2['ga4_bad'][:5]}")
    if c2["ua_found"]:
        print(f"       UA 残存例: {c2['ua_found'][:5]}")

    c3 = checks["redirects_clean"]
    print(f"[{mark(c3['pass'])}] 3. リダイレクト HTML 検査 (GA4/AdSense 混入なし): 混入={len(c3['leaked_files'])}")
    if c3["leaked_files"]:
        print(f"       混入例: {c3['leaked_files'][:5]}")

    c4 = checks["no_excluded_leaks"]
    print(f"[{mark(c4['pass'])}] 4. 除外ページ漏洩検査: 漏洩={len(c4['leaked_files'])}")
    if c4["leaked_files"]:
        print(f"       漏洩例: {c4['leaked_files'][:5]}")

    c5 = checks["asciidoc_samples"]
    print(f"[{mark(c5['pass'])}] 5. AsciiDoc_Sample_003〜007.html 存在確認: 欠損={len(c5['missing'])}")
    if c5["missing"]:
        print(f"       欠損: {c5['missing']}")

    c6 = checks["index_title"]
    print(f"[{mark(c6['pass'])}] 6. index.html タイトル確認: {c6['title']!r}")

    c7 = checks["sitemap"]
    print(f"[{mark(c7['pass'])}] 7. sitemap.xml 検証: urls={c7['url_count']}, errors={len(c7['errors'])}")
    for err in c7["errors"]:
        print(f"       {err}")

    c8 = checks["quality"]
    q_label = mark(c8["pass"], warn_only=not args.strict)
    tag_info = f" (tag={','.join(c8['tag_filter'])})" if c8["tag_filter"] else ""
    print(
        f"[{q_label}] 8. 品質検査{tag_info}: 対象={c8['checked_pages']}件, "
        f"tc-tiddlylink-missing={len(c8['tc_tiddlylink_missing'])}ページ, "
        f"画像欠損={len(c8['missing_local_images'])}件"
        + (f", 出力未生成={len(c8['missing_tag_pages'])}件" if c8["missing_tag_pages"] else "")
    )
    for item in c8["missing_tag_pages"][:10]:
        print(f"       [MISSING_HTML] {item}")
    for item in c8["tc_tiddlylink_missing"][:10]:
        print(f"       [MISSING_LINK] {item['file']} ({item['count']})")
    for item in c8["missing_local_images"][:10]:
        print(f"       [MISSING_IMG]  {item['file']} -> {item['src']}")

    sys.exit(0 if overall_ok else 1)


if __name__ == "__main__":
    main()
