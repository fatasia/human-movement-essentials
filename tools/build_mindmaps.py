#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""脑图生成器：tools/mindmaps/*.json -> mindmaps/*.png

用法：
    python tools/build_mindmaps.py            # 生成全部
    python tools/build_mindmaps.py mm03       # 只生成文件名含 mm03 的

JSON 格式：
{
  "file": "mm00-overview",
  "root": "中心主题",
  "branches": [
    {"label": "分支名", "leaves": ["关键词|一句话说明", "纯文本叶子"]}
  ]
"|" 前的部分加粗，便于扫读。配色默认按顺序循环，可用 "color": 0-8 指定。
"""
import json
import sys
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402

matplotlib.rcParams["axes.unicode_minus"] = False
# 按平台挑选可用的中文字体（Windows / macOS / Linux）
_CANDIDATES = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC",
               "Hiragino Sans GB", "SimHei", "WenQuanYi Micro Hei"]
matplotlib.rcParams["font.family"] = ["sans-serif"]
matplotlib.rcParams["font.sans-serif"] = [
    f for f in _CANDIDATES if f in {x.name for x in matplotlib.font_manager.fontManager.ttflist}
] or _CANDIDATES[:1]

DPI = 96          # 逻辑像素：1 逻辑像素 = 屏幕上 1px
SCALE = 2         # 输出倍率，保证高分屏与点开放大时清晰

PAD = 30
ROOT_FS, BR_FS, LEAF_FS = 21, 15, 13      # 字号（逻辑 px）
LINE_H = 1.42                              # 叶子行高倍数
LEAF_GAP, BRANCH_GAP = 10, 26
GAP_ROOT, GAP_LEAF = 50, 26
LEAF_MAX_EM, BR_MAX_EM = 13.5, 7.5

PALETTE = ["#E4572E", "#F2A516", "#5C9E31", "#1F9E89", "#2E86AB",
           "#5E60CE", "#9B5DE5", "#D81E5B", "#7A6A5A"]
INK = "#1F2A44"
LEAF_INK = "#2B3140"
ROOT_BG = "#1F2A44"
PUNCT_END = "，。、；：）】》”’,.;:)"


def blend(c, other, t):
    """把颜色 c 向 other 混合，t=0 得到 c，t=1 得到 other。"""
    a = np.array(matplotlib.colors.to_rgb(c))
    b = np.array(matplotlib.colors.to_rgb(other))
    return tuple(a * (1 - t) + b * t)


def dwidth(s):
    """估算显示宽度（以全角字符 = 1）。"""
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 0.33
        elif unicodedata.east_asian_width(ch) in ("W", "F"):
            w += 1.0
        elif ch.isupper():
            w += 0.68
        elif ch.isdigit():
            w += 0.58
        else:
            w += 0.56
    return w


def tokenize(s):
    """中文按字、英文数字按词切分；收尾标点不单独成 token。"""
    toks, buf = [], ""
    for ch in s:
        if ch == " ":
            if buf:
                toks.append(buf)
                buf = ""
            toks.append(" ")
        elif ord(ch) < 128 and (ch.isalnum() or ch in "-+./:%°²³~<>"):
            buf += ch
        else:
            if buf:
                toks.append(buf)
                buf = ""
            toks.append(ch)
    if buf:
        toks.append(buf)
    merged = []
    for t in toks:
        if merged and len(t) == 1 and t in PUNCT_END and merged[-1] != " ":
            merged[-1] += t
        else:
            merged.append(t)
    return merged


def _merge(tokens):
    """合并同样式的相邻片段，只去掉行首、行尾的空格（保留词与说明之间的间隔）。"""
    runs, n = [], len(tokens)
    for i, (tok, style) in enumerate(tokens):
        if tok == " " and (i == 0 or i == n - 1):
            continue
        if runs and runs[-1][1] == style:
            runs[-1] = (runs[-1][0] + tok, style)
        else:
            runs.append((tok, style))
    return runs


def layout_leaf(key, desc):
    """叶子排版：整句放得下就一行；放不下则加粗关键词独占一行，说明另起一行。"""
    if key and desc:
        key_runs = [(t, "bold") for t in tokenize(key)]
        total = dwidth(key) + dwidth("  ") + dwidth(desc)
        if total <= LEAF_MAX_EM:
            return [_merge(key_runs + [(" ", "normal"), (" ", "normal")] + [(t, "normal") for t in tokenize(desc)])]
        return [_merge(key_runs)] + wrap_runs([(desc, "normal")], LEAF_MAX_EM)
    text = key or desc
    return wrap_runs([(text, "bold" if key else "normal")], LEAF_MAX_EM)


def wrap_label(label, max_em):
    """分支名：放不下时优先在 " · " 处断行。"""
    if " · " in label and dwidth(label) > max_em:
        head, tail = label.split(" · ", 1)
        return [[(head, "bold")], [(tail, "bold")]]
    return wrap_runs([(label, "bold")], max_em)


_BREAK_AFTER = "·，、：；,:;/"
_WORD_CHARS = set("-+./:%°²³~<>")


def _break_cost(prev_tok, next_tok):
    """在两个片段之间断行的代价：标点后、空格旁、英文词边界为 0，汉字词中间最高。"""
    if not prev_tok or not next_tok:
        return 0.0
    if prev_tok == " " or next_tok == " ":
        return 0.0
    if prev_tok[-1] in _BREAK_AFTER:
        return 0.0
    is_word = lambda t: len(t) > 1 and all(ord(c) < 128 and (c.isalnum() or c in _WORD_CHARS) for c in t)
    if is_word(prev_tok) or is_word(next_tok):
        return 0.3
    return 2.0


def _wrap_segment(toks, max_em):
    """最小参差断行（动态规划），并对"切断词组"的断点加罚分。"""
    n = len(toks)
    if n == 0:
        return []
    w = np.array([dwidth(t) for t, _ in toks])
    inf = float("inf")
    best, prev = [inf] * (n + 1), [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            if best[i] == inf:
                continue
            a, b = i, j
            while a < b and toks[a][0] == " ":
                a += 1
            while b > a and toks[b - 1][0] == " ":
                b -= 1
            width = w[a:b].sum()
            cost = (max_em - width) ** 2 if width <= max_em else 40 * (width - max_em) ** 2 + 100
            penalty = 0.0 if i == 0 else _break_cost(toks[i - 1][0], toks[i][0]) * 10
            val = best[i] + cost + penalty
            if val < best[j]:
                best[j], prev[j] = val, i
    lines, j = [], n
    while j > 0:
        i = prev[j]
        lines.append(_merge(toks[i:j]))
        j = i
    return lines[::-1]


def wrap_runs(runs, max_em):
    """runs: [(text, style)] -> [[(text, style), ...], ...]。文本中的换行符表示强制断行。"""
    toks = [(t, style) for text, style in runs for t in tokenize(text)]
    lines, seg = [], []
    for tok in toks:
        if tok[0] == "\n":
            lines += _wrap_segment(seg, max_em)
            seg = []
        else:
            seg.append(tok)
    return lines + _wrap_segment(seg, max_em)


def tapered_curve(p0, p1, w0, w1, color, ax, n=60):
    """从 p0 到 p1 的水平切向贝塞尔曲线，线宽从 w0 渐变到 w1。"""
    dx = p1[0] - p0[0]
    P = np.array([p0, (p0[0] + 0.45 * dx, p0[1]), (p1[0] - 0.45 * dx, p1[1]), p1], dtype=float)
    t = np.linspace(0, 1, n)[:, None]
    B = ((1 - t) ** 3) * P[0] + 3 * ((1 - t) ** 2) * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    dB = (3 * (1 - t) ** 2) * (P[1] - P[0]) + 6 * (1 - t) * t * (P[2] - P[1]) + 3 * t ** 2 * (P[3] - P[2])
    norm = np.stack([-dB[:, 1], dB[:, 0]], axis=1)
    norm /= (np.linalg.norm(norm, axis=1, keepdims=True) + 1e-9)
    w = (w0 + (w1 - w0) * t[:, 0])[:, None] / 2
    upper = B + norm * w
    lower = B - norm * w
    poly = np.vstack([upper, lower[::-1]])
    ax.fill(poly[:, 0], poly[:, 1], color=color, lw=0, antialiased=True)


def thin_curve(p0, p1, color, ax, lw=1.5):
    dx = p1[0] - p0[0]
    verts = [p0, (p0[0] + 0.5 * dx, p0[1]), (p1[0] - 0.5 * dx, p1[1]), p1]
    codes = [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4]
    ax.add_patch(PathPatch(MPath(verts, codes), fc="none", ec=color, lw=lw, capstyle="round", alpha=0.85))


def build(spec, out_path):
    root_text = spec["root"]
    branches = spec["branches"]
    n = len(branches)

    fig = plt.figure(dpi=DPI)
    renderer = fig.canvas.get_renderer()
    cache = {}

    def measure(text, fs, weight):
        k = (text, fs, weight)
        if k not in cache:
            t = fig.text(0, 0, text, fontsize=fs * 0.75, fontweight=weight)
            bb = t.get_window_extent(renderer=renderer)
            t.remove()
            cache[k] = (bb.width, bb.height)
        return cache[k]

    # ---------- 1. 文本排版（不依赖坐标） ----------
    root_w, root_h = measure(root_text, ROOT_FS, "bold")
    for i, b in enumerate(branches):
        b["_color"] = PALETTE[b.get("color", i) % len(PALETTE)]
        b["_blines"] = wrap_label(b["label"], BR_MAX_EM)
        b["_bw"] = max(measure("".join(t for t, _ in ln), BR_FS, "bold")[0] for ln in b["_blines"])
        b["_bh"] = len(b["_blines"]) * BR_FS * LINE_H
        b["_leaves"] = []
        for leaf in b["leaves"]:
            key, sep, desc = leaf.partition("|")
            lines = layout_leaf(key, desc if sep else "")
            item = {"lines": lines, "h": len(lines) * LEAF_FS * LINE_H,
                    "w": max(sum(measure(t, LEAF_FS, s)[0] for t, s in ln) for ln in lines)}
            b["_leaves"].append(item)
        b["_h"] = sum(it["h"] for it in b["_leaves"]) + LEAF_GAP * (len(b["_leaves"]) - 1)
        b["_lw"] = max((it["w"] for it in b["_leaves"]), default=0)

    # ---------- 2. 左右分组：保持顺序的连续切分，使两侧高度最接近 ----------
    if n == 1:
        k = 0
    else:
        k = min(range(1, n), key=lambda i: abs(_side_h(branches[:i]) - _side_h(branches[i:])))
    right, left = branches[:k], branches[k:]
    root_bw, root_bh = root_w + 34, root_h + 22

    def extent(side):
        return GAP_ROOT + max((b["_bw"] + 24 for b in side), default=0) + GAP_LEAF + \
            max((b["_lw"] for b in side), default=0)

    W = PAD + extent(left) + root_bw + extent(right) + PAD
    H = max(2 * PAD + root_bh, 2 * PAD + _side_h(right), 2 * PAD + _side_h(left))

    fig.set_size_inches(W / DPI, H / DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    cx = PAD + extent(left) + root_bw / 2
    cy = H / 2

    # ---------- 3. 连线与节点 ----------
    def draw_side(side, is_right):
        if not side:
            return
        y0 = (H - _side_h(side)) / 2
        y = y0
        for b in side:
            color = b["_color"]
            bw, bh = b["_bw"] + 24, b["_bh"] + 16
            ly = y
            leaf_centers = []
            for it in b["_leaves"]:
                yc = ly + it["h"] / 2
                leaf_centers.append(yc)
                ly += it["h"] + LEAF_GAP
            by = (leaf_centers[0] + leaf_centers[-1]) / 2 if leaf_centers else y + b["_h"] / 2
            # 连线先画，压在盒子下面
            if is_right:
                x_root = cx + root_bw / 2
                x_box_in, x_box_out = x_root + GAP_ROOT, x_root + GAP_ROOT + bw
                x_leaf = x_box_out + GAP_LEAF
            else:
                x_root = cx - root_bw / 2
                x_box_out = x_root - GAP_ROOT - bw
                x_box_in, x_leaf = x_root - GAP_ROOT, x_box_out - GAP_LEAF
            tapered_curve((x_root, cy), (x_box_in, by), 8, 3.5, color, ax)
            for it, yc in zip(b["_leaves"], leaf_centers):
                tip = x_leaf - 7 if is_right else x_leaf + 7
                thin_curve((x_box_out, by), (tip, yc), color, ax)
                ax.add_patch(Circle((tip, yc), 2.6, color=color, lw=0))
            # 分支盒子
            ax.add_patch(FancyBboxPatch(
                (x_box_in if is_right else x_box_out, by - bh / 2), bw, bh,
                boxstyle="round,pad=0,rounding_size=10",
                fc=blend(color, "white", 0.86), ec=color, lw=1.4))
            for j, ln in enumerate(b["_blines"]):
                ax.text((x_box_in + x_box_out) / 2, by - b["_bh"] / 2 + BR_FS * LINE_H * (j + 0.5),
                        "".join(t for t, _ in ln), ha="center", va="center",
                        fontsize=BR_FS * 0.75, fontweight="bold", color=blend(color, "black", 0.25))
            # 叶子文字
            ly = y
            for it in b["_leaves"]:
                for j, ln in enumerate(it["lines"]):
                    yc = ly + LEAF_FS * LINE_H * (j + 0.5)
                    # 两侧都按从左到右排版；左侧只是整行右对齐到分支
                    x = x_leaf if is_right else x_leaf - sum(measure(t, LEAF_FS, s)[0] for t, s in ln)
                    for t, s in ln:
                        ax.text(x, yc, t, ha="left", va="center", fontsize=LEAF_FS * 0.75,
                                fontweight="bold" if s == "bold" else "normal",
                                color=INK if s == "bold" else LEAF_INK)
                        x += measure(t, LEAF_FS, s)[0]
                ly += it["h"] + LEAF_GAP
            y += b["_h"] + BRANCH_GAP

    draw_side(right, True)
    draw_side(left, False)

    # 根节点
    ax.add_patch(FancyBboxPatch((cx - root_bw / 2, cy - root_bh / 2), root_bw, root_bh,
                                boxstyle="round,pad=0,rounding_size=15", fc=ROOT_BG, ec="none"))
    ax.text(cx, cy, root_text, ha="center", va="center", fontsize=ROOT_FS * 0.75,
            fontweight="bold", color="white")

    fig.savefig(out_path, dpi=DPI * SCALE, facecolor="white")
    plt.close(fig)
    return W, H


def _side_h(side):
    return sum(b["_h"] for b in side) + BRANCH_GAP * (len(side) - 1)


def main():
    here = Path(__file__).resolve().parent
    root = here.parent
    pattern = sys.argv[1] if len(sys.argv) > 1 else ""
    for jf in sorted((here / "mindmaps").glob("*.json")):
        spec = json.loads(jf.read_text(encoding="utf-8"))
        name = spec.get("file", jf.stem)
        if pattern and pattern not in name:
            continue
        out = root / "mindmaps" / f"{name}.png"
        w, h = build(spec, out)
        print(f"{name}.png  {w:.0f}x{h:.0f} logical px -> {w * SCALE:.0f}x{h * SCALE:.0f}")


if __name__ == "__main__":
    main()
