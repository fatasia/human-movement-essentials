#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多文件版结构校验：链接、图片、章节完整性、禁用词。

用法：
    python tools/check_docs.py          # 只报告
    python tools/check_docs.py -v       # 打印每条链接
    python tools/check_docs.py --self-test  # 正反例，不改正文

检查项：
  1. 本地 Markdown 链接的目标文件及 Docsify 标题/显式锚点
  2. 所有 ../images/ 与 ../mindmaps/ 图片是否存在
  3. docs/NN-*.md 是否连续（00–14）
  4. 01–13 章是否都有「原书覆盖对照」与「自测」
  5. README 开头（标题区 + 目录前）不得出现「内家/道家/中医/推拿」
  6. images/ 与 mindmaps/ 下是否有未被引用的图片
"""
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from html import escape, unescape
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'''(?<!\\)\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)''')
TAG = re.compile(r'<([a-z][\w-]*)\b([^<>]*)>', re.I)
ATTR = re.compile(r'''\s+([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''')
HEADING = re.compile(r'^ {0,3}#{1,6}\s+(.+?)\s*$')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
# Docsify 4 的 slugify 保留全角标点与 ≠；不能套用 GitHub 的标题算法。
PUNCT = re.compile(r'''[\u2000-\u206f\u2e00-\u2e7f\\'!"#$%&()*+,./:;<=>?@\[\]^`{|}~]''')
FORBIDDEN = ("内家", "道家", "中医", "推拿")
# 已纠正、不得回归的旧错句（正文、脑图数据与图脚本都查）。
# 否定句里引用旧说法是允许的，例如"不能说翼外肌是唯一开口肌"。
STALE_PHRASES = {
    "翼外肌 | 开口、前伸（唯一开口肌）": "翼外肌不是唯一开口肌",
    "先旋转（盘-髁），后滑动（盘-颞）": "开口时转动与滑动相互重叠",
    "屈髋同时屈膝，股直肌使不上劲": "股直肌屈髋、伸膝时两端同时缩短",
    "支撑侧骨盆下沉，或躯干倒向支撑侧": "单腿支撑时下沉的是非支撑侧",
    "超载即伤，渐进即强": "负荷与恢复要一起看，不能由超载直接判定损伤",
    "第二次呼吸会来，别停下": "胸痛、晕厥等异常应停止并就医",
    "等臂：既不省力也不费力": "是否省力取决于两侧力臂",
    "刚度|应力-应变曲线的斜率": "结构刚度是力-变形曲线的斜率",
    "膝超伸：膝中心在垂线后方 | 小腿三头肌、股四头肌 | 腘绳肌、比目鱼肌": "去掉未核实的比目鱼肌归因",
}
STRUCT_CHAPTERS = [f"{i:02d}" for i in range(1, 14)]

if hasattr(sys.stdout, 'reconfigure'):  # Windows 控制台默认编码可能不是 UTF-8
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def read(p):
    return p.read_text(encoding="utf-8")


@dataclass
class Page:
    anchors: Counter = field(default_factory=Counter)
    links: list = field(default_factory=list)


def heading_id(title):
    custom = re.search(r'(?:^|\s):id=([\w%-]+)', title, re.ASCII)
    if custom:
        title = custom[1]
    else:
        title = re.sub(r'\s+#+$', '', title)
        title = LINK.sub(lambda m: m[0][1:m[0].index(']')], title)
        title = TAG.sub('', re.sub(r'</[\w-]+>', '', title))
        title = re.sub(r'(?<!\w)(_+)(.+?)\1(?!\w)', r'\2', title)
        title = escape(unescape(title)).replace('&#x27;', '&#39;')
    slug = PUNCT.sub('', re.sub(r'[A-Z]+', lambda m: m[0].lower(), title.strip()))
    return re.sub(r'^([0-9])', r'_\1', re.sub(r'[\s-]+', '-', slug))


def scan(text):
    page = Page()
    counts: Counter[str] = Counter()
    fence, comment = '', False
    for n, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = ''
            continue
        mark = FENCE.match(line)
        if mark and not comment:
            fence = mark[1]
            continue
        if comment:
            _, end, line = line.partition('-->')
            if not end:
                continue
            comment = False
        line = re.sub(r'<!--.*?-->', '', line)
        line, start, _ = line.partition('<!--')
        comment = bool(start)
        heading = HEADING.match(line)
        if heading:
            base = heading_id(heading[1])
            suffix = counts[base]
            page.anchors[f'{base}-{suffix}' if suffix else base] += 1
            counts[base] += 1
        line = re.sub(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)', '', line)
        for m in LINK.finditer(line):
            label = m[0][1:m[0].index(']')]
            card = re.fullmatch(r'\s*(?:动作卡\s*)?(E[0-9]{2})(?:\s+(?!.*\bE[0-9]{2}).+)?\s*', label, re.I)
            page.links.append((n, unescape(m[1] or m[2]), card[1].lower() if card else ''))
        for tag, raw in TAG.findall(line):
            attrs = {k.lower(): unescape(a or b or c) for k, a, b, c in ATTR.findall(raw)}
            if attrs.get('id'):
                page.anchors[attrs['id']] += 1
            attr = {'img': 'src', 'a': 'href'}.get(tag.lower())
            if attr and attr in attrs:
                page.links.append((n, attrs[attr], ''))
    return page


def check_links(root, pages, verbose=False):
    errors, warnings, checked, used = [], [], 0, set()
    for f, page in pages.items():
        for n, raw, card in page.links:
            where = f'{f.relative_to(root)}:{n} → {raw}'
            try:
                url = urlsplit(raw)
            except ValueError as exc:
                errors.append(f'{where}（链接格式无效：{exc}）')
                continue
            if url.scheme or url.netloc:
                continue
            if url.query:
                # ?id= 是 docsify 专属写法：GitHub 仓库页与离线阅读版都不会跳到目标位置。
                errors.append(f"{where}（链接用了查询参数，请改为 文件.md#显式锚点）")
                continue
            target = unquote(url.path)
            fragment = unquote(url.fragment) or parse_qs(url.query).get('id', [''])[0]
            path = ((root / target.lstrip('/')) if target.startswith('/') else
                    (f.parent / target if target else f)).resolve()
            checked += 1
            if not path.is_relative_to(root):
                warnings.append(f'{where}（指向仓库外）')
                continue
            if path.is_dir():
                path = path / 'README.md'
            if not path.is_file():
                errors.append(f'{where}（文件不存在）')
                continue
            if card and path == root / 'docs' / 'exercises.md' and fragment.split('-')[0] != card:
                errors.append(f'{where}（动作卡编号不符：链接文字为 {card.upper()}）')
                continue
            if fragment and path.suffix.lower() == '.md':
                anchors = pages[path].anchors if path in pages else scan(read(path)).anchors
                if anchors[fragment] != 1:
                    why = '锚点不存在' if not anchors[fragment] else '锚点重复'
                    errors.append(f'{where}（{why}：{path.relative_to(root)}#{fragment}）')
                    continue
            used.add(path)
            if verbose:
                print(f'  ok  {where}')
    return errors, warnings, checked, used


def check_stale_phrases(files):
    """返回所有出现已纠正旧错句的 (文件, 旧句, 应改为) 列表。"""
    hits = []
    for f in files:
        text = read(f)
        for stale, fixed in STALE_PHRASES.items():
            if stale in text:
                try:
                    rel = f.relative_to(ROOT)
                except ValueError:  # 自测用的临时目录等仓库外路径
                    rel = f
                hits.append((rel, stale, fixed))
    return hits


def main():
    verbose = "-v" in sys.argv
    md_files = sorted(ROOT.glob('*.md')) + sorted((ROOT / 'docs').rglob('*.md'))
    pages = {f: scan(read(f)) for f in md_files}
    errors, warnings, checked, used = check_links(ROOT, pages, verbose)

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

    # 已纠正的旧错句不得回归（正文 + 脑图数据 + 图脚本）
    stale_files = md_files + sorted((ROOT / "tools" / "mindmaps").glob("*.json")) + [
        ROOT / "tools" / "build_diagrams.py", ROOT / "_sidebar.md"]
    for rel, stale, fixed in check_stale_phrases(stale_files):
        errors.append(f"{rel} 出现已纠正的旧错句「{stale}」→ 应为：{fixed}")

    # 未引用图片
    for sub in ("images", "mindmaps"):
        for img in sorted((ROOT / sub).glob("*")):
            if img.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                continue
            if img.resolve() not in used:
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


def self_test():
    """同一来源页走真实文件解析、坏链诊断与修正后的重检。"""
    from tempfile import TemporaryDirectory
    from unittest import TestCase

    test = TestCase()
    with TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        src, dst = root / 'README.md', root / 'docs' / '动作 卡.md'
        dst.parent.mkdir()
        dst.write_text('## 9.3 部位 ≠ 来源\n## 标题 :id=step\n## 标题 :id=step\n'
                       '<a id="move-squat"></a>\n~~~md\n<a id="example"></a>\n~~~\n', encoding='utf-8')
        good = ('[跨章](docs/动作%20卡.md#_93-部位-≠-来源)\n'
                '[卡](</docs/动作 卡.md#move-squat> "示范")\n'
                '[重复标题](docs/动作%20卡.md#step-1)\n'
                '## 开始\n[本页](#开始)\n[外链](https://example.org/#anything)\n'
                '````md\n```\n[假](不存在.md)\n````\n`[假](不存在.md)`\n'
                '<!--\n[注释](不存在.md)\n-->\n')

        def check(content):
            src.write_text(content, encoding='utf-8')
            return check_links(root, {f: scan(read(f)) for f in (src, dst)})

        errors, warnings, checked, used = check(good)
        test.assertEqual((errors, warnings, checked, used), ([], [], 4, {src, dst}))
        for link, reason in (('docs/missing.md#step', '文件不存在'),
                             ('docs/动作%20卡.md#example', '锚点不存在'),
                             ('docs/动作%20卡.md#开始', '锚点不存在'),
                             ('#move-squat', '锚点不存在'),
                             ('docs/动作%20卡.md?id=step-1', '链接用了查询参数')):
            errors, *_ = check(f'[坏链]({link})')
            test.assertEqual(len(errors), 1)
            test.assertIn('README.md:1', errors[0])
            test.assertIn(reason, errors[0])
        errors, warnings, *_ = check('[越界](../outside.md)')
        test.assertEqual((len(errors), len(warnings)), (0, 1))
        cards = dst.with_name('exercises.md')
        cards.write_text('### E01 椅子坐站\n### E02 触墙髋铰链\n', encoding='utf-8')
        test.assertEqual(check('[E01 椅子坐站](docs/exercises.md#e01-椅子坐站)')[0], [])
        for wrong in ('#e02-触墙髋铰链', ''):
            test.assertIn('动作卡编号不符', check(f'[E01 椅子坐站](docs/exercises.md{wrong})')[0][0])
        test.assertEqual(check('[E01–E13](docs/exercises.md)')[0], [])
        original = read(dst)
        dst.write_text(original + '<a id="move-squat"></a>', encoding='utf-8')
        test.assertIn('锚点重复', check(good)[0][0])
        dst.write_text(original, encoding='utf-8')
        test.assertEqual(check(good)[0], [])
    # 旧错句防回归：干净时无命中；含旧句时报出；否定句里引用旧说法不算
    with TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        clean = root / 'docs' / '02-kinesiology.md'
        clean.parent.mkdir()
        clean.write_text('开口主要靠翼外肌下头、舌骨上肌群与重力，所以不能说"翼外肌是唯一开口肌"。\n', encoding='utf-8')
        test.assertEqual(check_stale_phrases([clean]), [])
        bad = clean.with_name('03-biomechanics.json')
        bad.write_text('{"leaves": ["负荷法则|超载即伤，渐进即强"]}\n', encoding='utf-8')
        hits = check_stale_phrases([clean, bad])
        test.assertEqual(len(hits), 1)
        test.assertIn('超载即伤，渐进即强', hits[0][1])
    print('自检通过：跨章、动作卡、编码、标题消歧、相对路径、坏链与恢复、旧错句防回归。')
    return 0


if __name__ == "__main__":
    try:
        sys.exit(self_test() if '--self-test' in sys.argv else main())
    except (OSError, UnicodeError) as exc:
        sys.exit(f'文档读取失败，请核对文件与编码：{exc}')
