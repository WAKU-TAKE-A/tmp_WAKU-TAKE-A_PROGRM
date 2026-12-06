#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tw_tool.py - エージェント用 TiddlyWiki 単一 HTML (index_base.html) 読み取り・編集・監査ツール

index_base.html 内の <script class="tiddlywiki-tiddler-store" type="application/json"> を
安全にパース・検索・更新・差分比較・静的監査する。Python 3 標準ライブラリのみを使用。
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

for _stream_name in ("stdout", "stderr", "stdin"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        if _stream_name == "stdin":
            _stream.reconfigure(encoding="utf-8")
        else:
            _stream.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = REPO_ROOT / "index_base.html"

STORE_RE = re.compile(
    r'(<script\b[^>]*class="tiddlywiki-tiddler-store"[^>]*>)(.*?)(</script>)',
    re.S,
)

# etc/build_site.py と同一の公開除外条件
EXCLUDE_PREFIXES = ("★★★", "TopThumbnail_")
EXCLUDE_SUFFIXES = ("のフッター",)
EXCLUDE_TITLES = {"GettingStarted", "IconGallery", "$:/StoryList"}

IMG_WIKI_RE = re.compile(r"\[img\b[^\[]*\[([^\[\]\n]+)\]\]")
IMG_HTML_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.I)
IMG_MD_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
WIKILINK_RE = re.compile(r"\[\[([^\[\]\n]+)\]\]")
URL_RE = re.compile(r"https?://[^\s<>\"'\]\)]+")


def die(msg: str, code: int = 1) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def parse_tags(tag_str: str | None) -> list[str]:
    if not tag_str:
        return []
    return [m[0] or m[1] for m in re.findall(r"\[\[([^\]]+)\]\]|(\S+)", tag_str)]


def tw_timestamp() -> str:
    now = datetime.now(timezone.utc)
    return now.strftime("%Y%m%d%H%M%S") + f"{now.microsecond // 1000:03d}"


def is_system(title: str) -> bool:
    return title.startswith("$:/")


def is_excluded(title: str) -> bool:
    return (
        title.startswith(EXCLUDE_PREFIXES)
        or title.endswith(EXCLUDE_SUFFIXES)
        or title in EXCLUDE_TITLES
    )


def load_store_from_html(html_text: str, label: str = "HTML") -> tuple[str, list[dict], str]:
    matches = list(STORE_RE.finditer(html_text))
    if len(matches) != 1:
        die(f"{label} 内の tiddlywiki-tiddler-store 数が想定外です: {len(matches)} 件")
    m = matches[0]
    prefix = html_text[: m.start()] + m.group(1)
    body = m.group(2)
    suffix = m.group(3) + html_text[m.end() :]
    try:
        tiddlers = json.loads(body)
    except json.JSONDecodeError as e:
        die(f"{label} の tiddler store JSON パースに失敗しました: {e}")
    if not isinstance(tiddlers, list):
        die(f"{label} の tiddler store が JSON 配列ではありません")
    return prefix, tiddlers, suffix


def load_store(path: Path) -> tuple[str, list[dict], str]:
    if not path.is_file():
        die(f"ソースファイルが見つかりません: {path}")
    html_text = path.read_text(encoding="utf-8")
    return load_store_from_html(html_text, str(path))


def serialize_tiddlers(tiddlers: list[dict]) -> str:
    lines = [
        json.dumps(t, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003C")
        for t in tiddlers
    ]
    body = "[" + ",\n".join(lines) + "]"
    if "</script>" in body.lower():
        die("シリアライズ結果に生の </script> が含まれているため書き込みを中止しました")
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as e:
        die(f"書き戻し前 JSON ラウンドトリップ検証に失敗しました: {e}")
    if len(parsed) != len(tiddlers):
        die("書き戻し前 JSON 検証で tiddler 件数が一致しません")
    return body


def save_store(path: Path, prefix: str, tiddlers: list[dict], suffix: str) -> None:
    body = serialize_tiddlers(tiddlers)
    content = prefix + body + suffix
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tmp_path = Path(tf.name)
            tf.write(content)
            tf.flush()
            os.fsync(tf.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def find_tiddler(tiddlers: list[dict], title: str) -> tuple[int, dict] | tuple[None, None]:
    for idx, t in enumerate(tiddlers):
        if t.get("title") == title:
            return idx, t
    return None, None


def suggest_titles(tiddlers: list[dict], title: str, limit: int = 5) -> list[str]:
    all_titles = [t.get("title", "") for t in tiddlers if not is_system(t.get("title", ""))]
    lower = title.lower()
    substr = [t for t in all_titles if lower in t.lower()]
    fuzzy = difflib.get_close_matches(title, all_titles, n=limit, cutoff=0.4)
    seen: set[str] = set()
    out: list[str] = []
    for cand in substr + fuzzy:
        if cand not in seen:
            seen.add(cand)
            out.append(cand)
        if len(out) >= limit:
            break
    return out


def require_tiddler(tiddlers: list[dict], title: str) -> tuple[int, dict]:
    idx, t = find_tiddler(tiddlers, title)
    if t is None or idx is None:
        cands = suggest_titles(tiddlers, title)
        msg = f"tiddler が見つかりません: {title!r}"
        if cands:
            msg += "\n候補: " + ", ".join(repr(c) for c in cands)
        die(msg)
    return idx, t  # type: ignore[return-value]


def matches_tags(tiddler: dict, required_tags: list[str] | None) -> bool:
    if not required_tags:
        return True
    tags = set(parse_tags(tiddler.get("tags", "")))
    return all(req in tags for req in required_tags)


def filter_tiddlers(
    tiddlers: list[dict],
    tags: list[str] | None = None,
    include_system: bool = False,
    published_only: bool = False,
    title_grep: str | None = None,
) -> list[dict]:
    rx = None
    if title_grep:
        try:
            rx = re.compile(title_grep)
        except re.error as e:
            die(f"--grep の正規表現が不正です: {e}")
    out: list[dict] = []
    for t in tiddlers:
        title = t.get("title", "")
        if published_only:
            if is_system(title) or is_excluded(title):
                continue
        elif not include_system and is_system(title):
            continue
        if not matches_tags(t, tags):
            continue
        if rx and not rx.search(title):
            continue
        out.append(t)
    return out


def show_text_diff(title: str, old_text: str, new_text: str, label_a: str = "before", label_b: str = "after") -> None:
    diff_lines = list(
        difflib.unified_diff(
            old_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=f"{label_a}/{title}",
            tofile=f"{label_b}/{title}",
        )
    )
    if not diff_lines:
        print("(text に差分なし)")
        return
    for line in diff_lines:
        sys.stdout.write(line if line.endswith("\n") else line + "\n")


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def cmd_list(args: argparse.Namespace) -> None:
    _, tiddlers, _ = load_store(Path(args.source))
    items = filter_tiddlers(
        tiddlers,
        tags=args.tag,
        include_system=args.all,
        published_only=args.published_only,
        title_grep=args.grep,
    )
    if args.json:
        payload = [
            {
                "title": t.get("title", ""),
                "tags": t.get("tags", ""),
                "parsed_tags": parse_tags(t.get("tags", "")),
                "modified": t.get("modified", ""),
                "created": t.get("created", ""),
                "type": t.get("type", ""),
                "lines": len((t.get("text") or "").splitlines()),
            }
            for t in items
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    print(f"count: {len(items)}")
    if not items:
        return
    print(f"{'TITLE':<42} {'MODIFIED':<17} {'LINES':>5}  {'TYPE':<22} TAGS")
    print("-" * 110)
    for t in items:
        title = t.get("title", "")
        mod = t.get("modified", "")[:17]
        lines = len((t.get("text") or "").splitlines())
        ttype = t.get("type", "")
        tags = t.get("tags", "")
        print(f"{title:<42} {mod:<17} {lines:>5}  {ttype:<22} {tags}")


def cmd_search(args: argparse.Namespace) -> None:
    _, tiddlers, _ = load_store(Path(args.source))
    items = filter_tiddlers(tiddlers, tags=args.tag, include_system=args.all)
    flags = re.IGNORECASE if args.ignore_case else 0
    pat = re.escape(args.pattern) if args.fixed else args.pattern
    try:
        rx = re.compile(pat, flags)
    except re.error as e:
        die(f"検索パターンが不正です: {e}")

    hits: list[dict] = []
    limit = args.max_matches
    for t in items:
        title = t.get("title", "")
        if args.in_title and rx.search(title):
            hits.append({"title": title, "line": 0, "text": f"[title] {title}"})
            if limit and len(hits) >= limit:
                break
        text = t.get("text") or ""
        for lineno, line in enumerate(text.splitlines(), 1):
            if rx.search(line):
                hits.append({"title": title, "line": lineno, "text": line})
                if limit and len(hits) >= limit:
                    break
        if limit and len(hits) >= limit:
            break

    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return

    for h in hits:
        if h["line"] == 0:
            print(f"{h['title']}: [title match]")
        else:
            print(f"{h['title']}:{h['line']}: {h['text']}")
    print(f"--- matches: {len(hits)} ---")


def cmd_get(args: argparse.Namespace) -> None:
    _, tiddlers, _ = load_store(Path(args.source))
    _, t = require_tiddler(tiddlers, args.title)
    text = t.get("text") or ""

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote text ({len(text)} chars) -> {out_path}")

    if args.json:
        print(json.dumps(t, ensure_ascii=False, indent=2))
        return

    if not args.text_only:
        meta = {k: v for k, v in t.items() if k != "text"}
        for k, v in meta.items():
            print(f"{k}: {v}")
        if not args.meta_only:
            print("---")

    if not args.meta_only and not (args.out and not args.lines and not args.text_only):
        if args.lines:
            for i, line in enumerate(text.splitlines(), 1):
                print(f"{i:>4}: {line}")
        else:
            sys.stdout.write(text if text.endswith("\n") or text == "" else text + "\n")


def cmd_set(args: argparse.Namespace) -> None:
    if args.file and args.stdin:
        die("--file と --stdin は同時に指定できません")

    source_path = Path(args.source)
    prefix, tiddlers, suffix = load_store(source_path)
    idx, existing = find_tiddler(tiddlers, args.title)

    if existing is None and not args.create:
        cands = suggest_titles(tiddlers, args.title)
        msg = f"tiddler が存在しません（新規作成するには --create を指定）: {args.title!r}"
        if cands:
            msg += "\n候補: " + ", ".join(repr(c) for c in cands)
        die(msg)
    if existing is not None and args.create:
        die(f"tiddler は既に存在します（--create なしで実行してください）: {args.title!r}")

    extra_fields: dict[str, str] = {}
    for item in args.field or []:
        if "=" not in item:
            die(f"--field は KEY=VAL 形式で指定してください: {item!r}")
        k, v = item.split("=", 1)
        k = k.strip()
        if not k or k == "title" or k == "text":
            die(f"--field に不正なキーが指定されました: {k!r}")
        extra_fields[k] = v

    new_text: str | None = None
    if args.file:
        fp = Path(args.file)
        if not fp.is_file():
            die(f"入力ファイルが見つかりません: {fp}")
        new_text = normalize_newlines(fp.read_text(encoding="utf-8"))
    elif args.stdin:
        new_text = normalize_newlines(sys.stdin.read())

    now = tw_timestamp()
    if existing is None:
        updated: dict = {
            "title": args.title,
            "created": now,
            "modified": now,
            "tags": args.tags or "",
            "type": args.type or "text/vnd.tiddlywiki",
            "text": new_text if new_text is not None else "",
        }
        updated.update(extra_fields)
        old_meta: dict = {}
        old_text = ""
        tiddlers.append(updated)
        action = "CREATE"
    else:
        old_meta = {k: v for k, v in existing.items() if k != "text"}
        old_text = existing.get("text") or ""
        updated = dict(existing)
        if args.tags is not None:
            updated["tags"] = args.tags
        if args.type is not None:
            updated["type"] = args.type
        updated.update(extra_fields)
        if new_text is not None:
            updated["text"] = new_text
        if not args.no_touch and "modified" not in extra_fields:
            updated["modified"] = now
        assert idx is not None
        tiddlers[idx] = updated
        action = "UPDATE"

    new_meta = {k: v for k, v in updated.items() if k != "text"}
    meta_changes = [
        (k, old_meta.get(k), new_meta.get(k))
        for k in sorted(set(old_meta) | set(new_meta))
        if old_meta.get(k) != new_meta.get(k)
    ]

    if args.dry_run:
        print(f"[DRY-RUN] {action}: {args.title}")
        for k, a, b in meta_changes:
            print(f"  meta {k}: {a!r} -> {b!r}")
        show_text_diff(args.title, old_text, updated.get("text") or "")
        return

    save_store(source_path, prefix, tiddlers, suffix)
    print(f"{action}: {args.title} (meta_changes={len(meta_changes)}, text_len={len(updated.get('text') or '')})")


def cmd_replace(args: argparse.Namespace) -> None:
    if (args.old is None) == (args.old_file is None):
        die("--old または --old-file のどちらか一方を指定してください")
    if (args.new is None) == (args.new_file is None):
        die("--new または --new-file のどちらか一方を指定してください")

    old_str = (
        normalize_newlines(Path(args.old_file).read_text(encoding="utf-8"))
        if args.old_file is not None
        else normalize_newlines(args.old)
    )
    new_str = (
        normalize_newlines(Path(args.new_file).read_text(encoding="utf-8"))
        if args.new_file is not None
        else normalize_newlines(args.new)
    )
    if old_str == "":
        die("--old に空文字列は指定できません")

    source_path = Path(args.source)
    prefix, tiddlers, suffix = load_store(source_path)
    idx, existing = require_tiddler(tiddlers, args.title)
    text = existing.get("text") or ""

    count = text.count(old_str)
    if count == 0:
        die(f"置換対象が見つかりません ({args.title!r})")
    if count > 1 and not args.all:
        die(f"置換対象が {count} 件見つかりました。1 件だけのはずか、全置換なら --all を指定してください ({args.title!r})")

    replaced = text.replace(old_str, new_str) if args.all else text.replace(old_str, new_str, 1)
    updated = dict(existing)
    updated["text"] = replaced
    if not args.no_touch:
        updated["modified"] = tw_timestamp()
    tiddlers[idx] = updated

    if args.dry_run:
        print(f"[DRY-RUN] REPLACE ({count} occurrence(s)): {args.title}")
        show_text_diff(args.title, text, replaced)
        return

    save_store(source_path, prefix, tiddlers, suffix)
    print(f"REPLACED {count} occurrence(s) in {args.title}")


def cmd_delete(args: argparse.Namespace) -> None:
    source_path = Path(args.source)
    prefix, tiddlers, suffix = load_store(source_path)
    idx, existing = require_tiddler(tiddlers, args.title)
    if args.dry_run:
        print(f"[DRY-RUN] DELETE: {args.title} (tags={existing.get('tags', '')!r}, modified={existing.get('modified', '')})")
        return
    del tiddlers[idx]
    save_store(source_path, prefix, tiddlers, suffix)
    print(f"DELETED: {args.title}")


def load_base_from_git(source_path: Path, ref: str) -> list[dict]:
    abs_src = source_path.resolve()
    try:
        rel = abs_src.relative_to(REPO_ROOT).as_posix()
        repo = REPO_ROOT
    except ValueError:
        repo = abs_src.parent
        rel = abs_src.name
    res = subprocess.run(
        ["git", "-C", str(repo), "show", f"{ref}:{rel}"],
        capture_output=True,
    )
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="replace").strip()
        die(f"git show {ref}:{rel} に失敗しました: {err}")
    html_text = res.stdout.decode("utf-8")
    _, base_tiddlers, _ = load_store_from_html(html_text, f"{ref}:{rel}")
    return base_tiddlers


def cmd_diff(args: argparse.Namespace) -> None:
    cur_path = Path(args.source)
    _, cur_tiddlers, _ = load_store(cur_path)
    if args.base:
        _, base_tiddlers, _ = load_store(Path(args.base))
        base_label = args.base
    else:
        base_tiddlers = load_base_from_git(cur_path, args.ref)
        base_label = args.ref

    base_map = {t.get("title", ""): t for t in base_tiddlers}
    cur_map = {t.get("title", ""): t for t in cur_tiddlers}
    all_titles = sorted(set(base_map) | set(cur_map))

    def keep(title: str) -> bool:
        if args.title and title != args.title:
            return False
        if not args.all and not args.title and is_system(title):
            return False
        if args.tag:
            b = base_map.get(title)
            c = cur_map.get(title)
            if not ((b and matches_tags(b, args.tag)) or (c and matches_tags(c, args.tag))):
                return False
        return True

    added: list[str] = []
    deleted: list[str] = []
    modified: list[tuple[str, dict, dict, int, int, list[str]]] = []

    for title in all_titles:
        if not keep(title):
            continue
        b = base_map.get(title)
        c = cur_map.get(title)
        if b is None and c is not None:
            added.append(title)
        elif b is not None and c is None:
            deleted.append(title)
        elif b is not None and c is not None and b != c:
            b_lines = (b.get("text") or "").splitlines()
            c_lines = (c.get("text") or "").splitlines()
            diff_raw = list(difflib.unified_diff(b_lines, c_lines, lineterm=""))
            plus = sum(1 for l in diff_raw if l.startswith("+") and not l.startswith("+++"))
            minus = sum(1 for l in diff_raw if l.startswith("-") and not l.startswith("---"))
            meta_keys = sorted(
                k for k in (set(b) | set(c)) - {"text"} if b.get(k) != c.get(k)
            )
            modified.append((title, b, c, plus, minus, meta_keys))

    print(f"diff ({base_label} -> {cur_path.name}): added={len(added)}, deleted={len(deleted)}, modified={len(modified)}")
    if not (added or deleted or modified):
        return

    for t in added:
        print(f"  + [ADD] {t}")
    for t in deleted:
        print(f"  - [DEL] {t}")
    for title, _, _, plus, minus, meta_keys in modified:
        meta_note = f" meta={','.join(meta_keys)}" if meta_keys else ""
        print(f"  ~ [MOD] {title} (+{plus}/-{minus}){meta_note}")

    if args.stat:
        return

    for title in added:
        print(f"\n=== ADDED: {title} ===")
        show_text_diff(title, "", cur_map[title].get("text") or "", base_label, "working")
    for title in deleted:
        print(f"\n=== DELETED: {title} ===")
        show_text_diff(title, base_map[title].get("text") or "", "", base_label, "working")
    for title, b, c, _, _, meta_keys in modified:
        print(f"\n=== MODIFIED: {title} ===")
        for k in meta_keys:
            print(f"  meta {k}: {b.get(k)!r} -> {c.get(k)!r}")
        show_text_diff(title, b.get("text") or "", c.get("text") or "", base_label, "working")


def strip_code_spans(text: str) -> str:
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    return cleaned


def resolve_local_file(target: str) -> bool:
    rel = target.split("#", 1)[0].split("?", 1)[0].strip()
    if rel.startswith("./"):
        rel = rel[2:]
    if not rel:
        return False
    return (REPO_ROOT / rel).is_file()


def cmd_audit(args: argparse.Namespace) -> None:
    _, tiddlers, _ = load_store(Path(args.source))
    all_titles = {t.get("title", "") for t in tiddlers}

    if args.title:
        _, target_t = require_tiddler(tiddlers, args.title)
        items = [target_t]
    else:
        items = filter_tiddlers(
            tiddlers,
            tags=args.tag,
            include_system=args.all,
            published_only=args.published_only,
        )

    missing_links: list[dict] = []
    missing_images: list[dict] = []
    urls_found: list[dict] = []

    for t in items:
        title = t.get("title", "")
        text = t.get("text") or ""
        cleaned = strip_code_spans(text)

        for raw in WIKILINK_RE.findall(cleaned):
            target = raw.split("|", 1)[1].strip() if "|" in raw else raw.strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "$:/")):
                continue
            if target in all_titles or resolve_local_file(target):
                continue
            missing_links.append({"title": title, "target": target, "raw": f"[[{raw}]]"})

        img_refs: list[str] = []
        for raw in IMG_WIKI_RE.findall(cleaned):
            target = raw.split("|", 1)[1].strip() if "|" in raw else raw.strip()
            img_refs.append(target)
        img_refs.extend(IMG_HTML_RE.findall(cleaned))
        img_refs.extend(IMG_MD_RE.findall(cleaned))

        for ref in img_refs:
            ref = ref.strip()
            if not ref or ref.startswith(("http://", "https://", "data:", "//")):
                continue
            if ref in all_titles or resolve_local_file(ref):
                continue
            missing_images.append({"title": title, "image": ref})

        if args.urls:
            seen_u: set[str] = set()
            for u in URL_RE.findall(text):
                u_clean = u.rstrip(".,;:)")
                if u_clean not in seen_u:
                    seen_u.add(u_clean)
                    urls_found.append({"title": title, "url": u_clean})

    result = {
        "checked_tiddlers": len(items),
        "missing_wikilinks": missing_links,
        "missing_images": missing_images,
    }
    if args.urls:
        result["urls"] = urls_found

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"checked: {len(items)}, missing_wikilinks: {len(missing_links)}, "
            f"missing_images: {len(missing_images)}"
        )
        for item in missing_links:
            print(f"  [LINK] {item['title']} -> {item['target']} ({item['raw']})")
        for item in missing_images:
            print(f"  [IMG]  {item['title']} -> {item['image']}")
        if args.urls:
            print(f"urls ({len(urls_found)}):")
            for item in urls_found:
                print(f"  {item['title']}: {item['url']}")

    if missing_links or missing_images:
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--source",
        default=argparse.SUPPRESS,
        help=f"対象 HTML ファイル (既定: {DEFAULT_SOURCE})",
    )

    ap = argparse.ArgumentParser(
        description="WAKU-TAKE-A PROGRAM (index_base.html) Tiddler 操作ツール"
    )
    ap.add_argument(
        "--source",
        default=str(DEFAULT_SOURCE),
        help=f"対象 HTML ファイル (既定: {DEFAULT_SOURCE})",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", parents=[common], help="tiddler 一覧表示")
    p_list.add_argument("--tag", action="append", help="指定タグを含むものに絞る (複数指定は AND)")
    p_list.add_argument("--grep", help="タイトルの正規表現フィルタ")
    p_list.add_argument("--all", action="store_true", help="$:/ システム tiddler も含める")
    p_list.add_argument("--published-only", action="store_true", help="公開対象のみ表示")
    p_list.add_argument("--json", action="store_true", help="JSON 形式で出力")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", parents=[common], help="本文・タイトル検索")
    p_search.add_argument("pattern", help="検索パターン (既定は正規表現)")
    p_search.add_argument("--fixed", action="store_true", help="リテラル文字列検索にする")
    p_search.add_argument("-i", "--ignore-case", action="store_true", help="大文字小文字を区別しない")
    p_search.add_argument("--tag", action="append", help="指定タグを含むものに絞る")
    p_search.add_argument("--in-title", action="store_true", help="タイトルも検索対象に含める")
    p_search.add_argument("--all", action="store_true", help="$:/ システム tiddler も含める")
    p_search.add_argument("--max-matches", type=int, help="最大ヒット件数")
    p_search.add_argument("--json", action="store_true", help="JSON 形式で出力")
    p_search.set_defaults(func=cmd_search)

    p_get = sub.add_parser("get", parents=[common], help="指定 tiddler の取得")
    p_get.add_argument("title", help="tiddler タイトル")
    p_get.add_argument("--meta-only", action="store_true", help="メタデータのみ表示")
    p_get.add_argument("--text-only", action="store_true", help="本文のみ表示")
    p_get.add_argument("--lines", action="store_true", help="行番号付きで表示")
    p_get.add_argument("--json", action="store_true", help="JSON 形式で出力")
    p_get.add_argument("--out", help="本文を指定ファイルへ UTF-8 LF で保存")
    p_get.set_defaults(func=cmd_get)

    p_set = sub.add_parser("set", parents=[common], help="tiddler の作成・更新")
    p_set.add_argument("title", help="tiddler タイトル")
    p_set.add_argument("--file", help="本文を読み込む UTF-8 ファイル")
    p_set.add_argument("--stdin", action="store_true", help="標準入力から本文を読み込む")
    p_set.add_argument("--tags", help="tags フィールド値")
    p_set.add_argument("--type", help="type フィールド値")
    p_set.add_argument("--field", action="append", help="追加フィールド (KEY=VAL)")
    p_set.add_argument("--create", action="store_true", help="新規作成時に指定 (既存時はエラー)")
    p_set.add_argument("--no-touch", action="store_true", help="modified を自動更新しない")
    p_set.add_argument("--dry-run", action="store_true", help="書き込まず差分だけ表示")
    p_set.set_defaults(func=cmd_set)

    p_rep = sub.add_parser("replace", parents=[common], help="tiddler 本文の部分文字列置換")
    p_rep.add_argument("title", help="tiddler タイトル")
    p_rep.add_argument("--old", help="置換前文字列")
    p_rep.add_argument("--old-file", help="置換前文字列ファイル (UTF-8)")
    p_rep.add_argument("--new", help="置換後文字列")
    p_rep.add_argument("--new-file", help="置換後文字列ファイル (UTF-8)")
    p_rep.add_argument("--all", action="store_true", help="一致する全箇所を置換 (既定は 1 件一致のみ許可)")
    p_rep.add_argument("--no-touch", action="store_true", help="modified を自動更新しない")
    p_rep.add_argument("--dry-run", action="store_true", help="書き込まず差分だけ表示")
    p_rep.set_defaults(func=cmd_replace)

    p_del = sub.add_parser("delete", parents=[common], help="tiddler の削除")
    p_del.add_argument("title", help="tiddler タイトル")
    p_del.add_argument("--dry-run", action="store_true", help="削除せず対象情報だけ表示")
    p_del.set_defaults(func=cmd_delete)

    p_diff = sub.add_parser("diff", parents=[common], help="tiddler 単位の差分比較")
    p_diff.add_argument("--ref", default="HEAD", help="比較元の git ref (既定: HEAD)")
    p_diff.add_argument("--base", help="git ではなくローカルの HTML ファイルと比較")
    p_diff.add_argument("--stat", action="store_true", help="変更サマリのみ表示")
    p_diff.add_argument("--title", help="指定タイトルのみ比較")
    p_diff.add_argument("--tag", action="append", help="指定タグを含むものに絞る")
    p_diff.add_argument("--all", action="store_true", help="$:/ システム tiddler も含める")
    p_diff.set_defaults(func=cmd_diff)

    p_audit = sub.add_parser("audit", parents=[common], help="内部 wikilink・ローカル画像参照の静的監査")
    p_audit.add_argument("--tag", action="append", help="指定タグを含むものに絞る")
    p_audit.add_argument("--title", help="指定タイトルのみ監査")
    p_audit.add_argument("--all", action="store_true", help="$:/ システム tiddler も含める")
    p_audit.add_argument("--published-only", action="store_true", help="公開対象のみ監査")
    p_audit.add_argument("--urls", action="store_true", help="外部 http(s):// URL 一覧も出力")
    p_audit.add_argument("--json", action="store_true", help="JSON 形式で出力")
    p_audit.set_defaults(func=cmd_audit)

    return ap


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
