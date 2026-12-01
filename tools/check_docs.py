#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多文件版结构校验：链接、图片、章节完整性、禁用词。

用法：
    python tools/check_docs.py          # 只报告
    python tools/check_docs.py -v       # 打印每条链接

检查项：
  1. 所有 markdown 相对链接指向的文件是否存在（含锚点剥离）
  2. 所有 ../images/ 与 ../mindmaps/ 图片是否存在
  3. docs/NN-*.md 是否连续（00–14）
  4. 01–13 章是否都有「原书覆盖对照」与「自测」
  5. README 开头（标题区 + 目录前）不得出现「内家/道家/中医/推拿」
  6. images/ 与 mindmaps/ 下是否有未被引用的图片
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMG_SRC = re.compile(r"<img[^>]*\ssrc=[\"']([^\"']+)[\"']", re.I)
FORBIDDEN = ("内家", "道家", "中医", "推拿")
STRUCT_CHAPTERS = [f"{i:02d}" for i in range(1, 14)]

try:  # Windows 控制台默认 GBK，强制 UTF-8 以免中文与符号报错
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def read(p):
    return p.read_text(encoding="utf-8")


def main():
    verbose = "-v" in sys.argv
    md_files = [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md"))
    errors, warnings, checked, used = [], [], 0, set()

    for f in md_files:
        if not f.exists():
            errors.append(f"缺少文件：{f}")
            continue
        text = read(f)
        rel = f.relative_to(ROOT)
        for raw in LINK.findall(text) + IMG_SRC.findall(text):
            target = raw.split("#", 1)[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            checked += 1
            path = (f.parent / target).resolve()
            try:
                path.relative_to(ROOT.resolve())
            except ValueError:
                warnings.append(f"{rel} → {raw}（指向仓库外）")
                continue
            if not path.exists():
                errors.append(f"{rel} → {raw}（文件不存在）")
            else:
                used.add(path.name)
                if verbose:
                    print(f"  ok  {rel} → {raw}")

    # 章节连续性
    chapters = sorted(p.stem[:2] for p in (ROOT / "docs").glob("[0-9][0-9]-*.md"))
    expect = [f"{i:02d}" for i in range(15)]
    missing = [c for c in expect if c not in chapters]
    if missing:
        errors.append(f"docs/ 缺章：{', '.join(missing)}")
    extra = [c for c in chapters if c not in expect]
    if extra:
        warnings.append(f"docs/ 有编号外的文件：{', '.join(extra)}")

    # 每章结构
    for num in STRUCT_CHAPTERS:
        hits = list((ROOT / "docs").glob(f"{num}-*.md"))
        if not hits:
            continue
        t = read(hits[0])
        name = hits[0].name
        if "原书覆盖对照" not in t and "覆盖对照" not in t:
            errors.append(f"{name} 缺「原书覆盖对照」")
        if "自测" not in t:
            errors.append(f"{name} 缺「自测」")
        if "上一章" not in t or "下一章" not in t:
            warnings.append(f"{name} 缺上/下一章导航")
        if "★" not in t:
            warnings.append(f"{name} 缺 ★ 一句话")

    # README 开头禁用词
    readme = read(ROOT / "README.md")
    head = readme.split("## 目录", 1)[0]
    bad = [w for w in FORBIDDEN if w in head]
    if bad:
        errors.append(f"README 开头出现禁用词：{'、'.join(bad)}")

    # 未引用图片
    for sub in ("images", "mindmaps"):
        for img in sorted((ROOT / sub).glob("*")):
            if img.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                continue
            if img.name not in used:
                warnings.append(f"{sub}/{img.name} 未被任何文档引用")

    print(f"\n检查 {len(md_files)} 个 Markdown 文件、{checked} 条相对链接")
    print(f"错误 {len(errors)} 项，警告 {len(warnings)} 项")
    for e in errors:
        print(f"  ✗ {e}")
    for w in warnings:
        print(f"  ! {w}")
    if not errors:
        print("  ✓ 结构与链接全部通过")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
