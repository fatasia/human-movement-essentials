#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示意图生成器：输出 images/dg-*.png（全部原创，无版权限制）。

用法：
    python tools/build_diagrams.py            # 生成全部
    python tools/build_diagrams.py gait       # 只生成名称含 gait 的
"""
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from dg_common import *  # noqa: E402,F401,F403
from pathlib import Path  # noqa: E402  (dg_common 里 Path 是 matplotlib 的，这里换回 pathlib)

import numpy as np  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, PathPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "images"
OUT.mkdir(exist_ok=True)


def path_arrow(ax, pts, color, lw=2, ms=13, ls="-", z=6):
    path = MPath(pts, [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1))
    ax.add_patch(FancyArrowPatch(path=path, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw,
                                 ls=ls, shrinkA=0, shrinkB=0, zorder=z))


def smooth(ax, pts, color, lw=2.4, ls="-", z=5):
    ax.add_patch(PathPatch(catmull(pts, closed=False), fc="none", ec=color, lw=lw, ls=ls, zorder=z))


def ymap(v, vmin, vmax, top, bottom):
    return bottom - (v - vmin) / (vmax - vmin) * (bottom - top)


# ---------------------------------------------------------------- 1 三面三轴
def f_planes():
    W, H = 960, 372
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "三面 · 三轴：所有运动命名的根",
            "运动发生在「面」内，绕着垂直于该面的「轴」转；⊙ 表示轴垂直穿出纸面")
    data = [("额状面（冠状面）", "前 / 后面观", "矢状轴", "外展 / 内收 · 侧屈", BLUE, "front"),
            ("矢状面", "侧面观", "额状轴", "屈 / 伸", RED, "side"),
            ("水平面（横断面）", "上面观", "垂直轴", "旋转 · 旋前 / 旋后", GREEN, "top")]
    pw, gap, y, ph = 293, 20, 74, 262
    for i, (name, view, axis, motions, col, kind) in enumerate(data):
        x = 20 + i * (pw + gap)
        box(ax, x, y, pw, ph, fc="white", ec=GRID)
        T(ax, x + 14, y + 22, name, 15, "bold", INK)
        T(ax, x + 14, y + 43, view, 12, color=MUTED)
        bh, by, x0 = 150, y + 60, x + 115
        cx, cy = x0 + 0.21 * bh, by + 0.40 * bh
        if kind == "front":
            body_front(ax, x0, by, bh)
            ax.add_patch(Rectangle((cx - 54, by + 6), 108, bh - 12, fc=col, alpha=0.20, ec=col, lw=1.2, zorder=6))
        elif kind == "side":
            body_side(ax, x0, by, bh)
            ax.add_patch(Rectangle((cx - 30, by + 6), 60, bh - 12, fc=col, alpha=0.20, ec=col, lw=1.2, zorder=6))
        else:
            ax.add_patch(Ellipse((cx, cy), 0.78 * bh, 0.40 * bh, fc=col, alpha=0.18, ec=col, lw=1.2, zorder=6))
            ax.add_patch(Ellipse((cx, cy + 0.06 * bh), 0.50 * bh, 0.27 * bh, fc=BODY, ec="none", zorder=3))
            for sx in (-1, 1):
                ax.plot([cx + sx * 0.22 * bh, cx + sx * 0.30 * bh], [cy + 0.02 * bh, cy + 0.12 * bh],
                        lw=0.055 * bh, solid_capstyle="round", color=BODY, zorder=2)
            ax.add_patch(Circle((cx, cy - 0.05 * bh), 0.085 * bh, fc=BODY, ec="none", zorder=4))
            ax.add_patch(Polygon([(cx - 0.02 * bh, cy - 0.145 * bh), (cx + 0.02 * bh, cy - 0.145 * bh),
                                  (cx, cy - 0.175 * bh)], closed=True, fc=BODY, ec="none", zorder=4))
            T(ax, cx, by + 2, "前", 11.5, color=MUTED, ha="center")
        ax.add_patch(Circle((cx, cy), 8, fc="white", ec=col, lw=2, zorder=8))
        ax.add_patch(Circle((cx, cy), 2.2, fc=col, ec="none", zorder=9))
        T(ax, x + 14, y + 226, f"绕 {axis}（⊙）", 13, "bold", col)
        T(ax, x + 14, y + 247, motions, 12.5)
    credit(ax, W, H)
    save(fig, OUT / "dg-planes.png")


# ---------------------------------------------------------------- 2 关节运动学
def f_arthro():
    W, H = 960, 384
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "关节运动学：滚动 · 滑动 · 旋转，与凹凸定律",
            "骨在动（骨运动学）的同时，关节面之间也在动（关节运动学）；后者决定关节会不会被「卡住」")
    pw, gap, y, ph = 293, 20, 74, 236
    for i in range(3):
        box(ax, 20 + i * (pw + gap), y, pw, ph, fc="white", ec=GRID)

    # ① 凸面在凹面上动
    x = 20
    cx, cy = x + 146, y + 168
    xs, ys = arc_pts((cx, cy + 112), 112, 52, 128)
    ax.plot(xs, ys, lw=12, color="#94A3B8", solid_capstyle="round", zorder=3)
    ax.add_patch(Circle((cx, cy - 34), 34, fc="#FDE2C8", ec=AMBER, lw=2.2, zorder=4))
    ax.add_patch(Circle((cx, cy - 34), 4, fc=AMBER, ec="none", zorder=5))
    xs, ys = arc_pts((cx, cy - 34), 46, 152, 30)
    path_arrow(ax, list(zip(xs, ys)), AMBER, lw=2.6, ms=15)
    arrow(ax, (cx + 30, cy - 12), (cx - 30, cy - 12), AMBER, lw=2.6, ms=15)
    T(ax, cx, cy - 98, "滚动 →", 12.5, "bold", AMBER, ha="center")
    T(ax, cx + 52, cy - 12, "← 滑动", 12.5, "bold", AMBER)
    T(ax, x + 14, y + 22, "① 凸面在凹面上运动", 15, "bold", INK)
    T(ax, x + 14, y + 43, "例：肱骨头在关节盂上外展", 12, color=MUTED)
    T(ax, x + 14, y + 206, "滚动与滑动方向相反", 13, "bold", INK)

    # ② 凹面在凸面上动
    x = 20 + pw + gap
    cx, cy = x + 146, y + 118
    xs, ys = arc_pts((cx, cy - 112), 112, -128, -52)
    ax.plot(xs, ys, lw=12, color="#94A3B8", solid_capstyle="round", zorder=3)
    xs, ys = arc_pts((cx, cy - 112), 123, -106, -74)
    ax.plot(xs, ys, lw=12, color="#FDE2C8", solid_capstyle="round", zorder=3)
    ax.plot(xs, ys, lw=12, color=AMBER, alpha=0.35, solid_capstyle="round", zorder=3)
    xs, ys = arc_pts((cx, cy - 112), 140, -100, -80)
    path_arrow(ax, list(zip(xs, ys)), AMBER, lw=2.6, ms=15)
    arrow(ax, (cx - 30, cy + 50), (cx + 30, cy + 50), AMBER, lw=2.6, ms=15)
    T(ax, cx + 58, cy + 34, "滚动 →", 12.5, "bold", AMBER)
    T(ax, cx, cy + 68, "滑动 →", 12.5, "bold", AMBER, ha="center")
    T(ax, x + 14, y + 22, "② 凹面在凸面上运动", 15, "bold", INK)
    T(ax, x + 14, y + 43, "例：伸膝时胫骨在股骨上滑动", 12, color=MUTED)
    T(ax, x + 14, y + 206, "滚动与滑动方向相同", 13, "bold", INK)

    # ③ 旋转
    x = 20 + 2 * (pw + gap)
    cx, cy = x + 146, y + 168
    xs, ys = arc_pts((cx, cy + 112), 112, 52, 128)
    ax.plot(xs, ys, lw=12, color="#94A3B8", solid_capstyle="round", zorder=3)
    ax.add_patch(Circle((cx, cy - 34), 34, fc="#FDE2C8", ec=AMBER, lw=2.2, zorder=4))
    for ang in (90, 210, 330):
        a = np.radians(ang)
        ax.plot([cx, cx + 26 * np.cos(a)], [cy - 34, cy - 34 - 26 * np.sin(a)], color=AMBER, lw=2, zorder=5)
    xs, ys = arc_pts((cx, cy - 34), 50, 120, -110)
    path_arrow(ax, list(zip(xs, ys)), AMBER, lw=2.6, ms=15)
    ax.add_patch(Circle((cx, cy - 3), 4.5, fc=INK, ec="white", lw=1.2, zorder=7))
    T(ax, cx + 66, cy - 74, "旋转", 12.5, "bold", AMBER)
    T(ax, x + 14, y + 22, "③ 旋转（自转）", 15, "bold", INK)
    T(ax, x + 14, y + 43, "例：桡骨头旋前 / 旋后", 12, color=MUTED)
    T(ax, x + 14, y + 206, "接触点不变，骨绕自身轴转", 13, "bold", INK)

    ny = y + ph + 12
    box(ax, 20, ny, 920, 46, fc=PANEL, ec="none")
    T(ax, 36, ny + 23, "临床用法：活动受限时先想「滑动够不够」。肩外展时肱骨头若向下滑动不足，就会向上滚、顶住肩峰 → 撞击样疼痛。",
      12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-arthrokinematics.png")


# ---------------------------------------------------------------- 3 肌肉两条曲线
def f_curves():
    W, H = 960, 404
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "肌肉的两个基本关系", "所有「练哪儿、怎么练」的问题，最后都落在这两条曲线上")
    pw, gap, y, ph = 450, 20, 74, 300
    for i in range(2):
        box(ax, 20 + i * (pw + gap), y, pw, ph, fc="white", ec=GRID)

    # 长度-张力
    x = 20
    T(ax, x + 16, y + 22, "① 长度 - 张力关系", 15, "bold", INK)
    T(ax, x + 16, y + 44, "太长或太短，主动张力都会下降", 12, color=MUTED)
    px0, py0, pwd, pht = x + 72, y + 66, 340, 164
    ax.plot([px0, px0], [py0, py0 + pht], color=GRID, lw=1)
    ax.plot([px0, px0 + pwd], [py0 + pht, py0 + pht], color=GRID, lw=1)
    L = np.linspace(40, 180, 400)
    sig = np.where(L < 100, 27.0, 23.0)
    active = np.exp(-0.5 * ((L - 100) / sig) ** 2)
    passive = np.where(L > 115, ((L - 115) / 65) ** 2 * 0.6, 0.0)
    for v, c, lw, lab in ((passive, RED, 2.2, "被动张力"), (active, BLUE, 2.2, "主动张力")):
        ax.plot([px0 + (l - 40) / 140 * pwd for l in L], [ymap(val, 0, 1.1, py0, py0 + pht) for val in v],
                color=c, lw=lw, zorder=5)
    ax.plot([px0 + (l - 40) / 140 * pwd for l in L], [ymap(val, 0, 1.1, py0, py0 + pht) for val in active + passive],
            color=INK, lw=2.8, zorder=6)
    for lv in (50, 100, 150):
        T(ax, px0 + (lv - 40) / 140 * pwd, py0 + pht + 14, f"{lv}%", 11, color=MUTED, ha="center")
    T(ax, px0 + pwd / 2, py0 + pht + 30, "肌肉长度（静息长度 = 100%）", 11.5, color=MUTED, ha="center")
    T(ax, px0 - 8, py0 + pht / 2, "张力", 11.5, color=MUTED, ha="right")
    T(ax, px0 + 12, py0 + 12, "过短：横桥搭不上", 11.5, color=BLUE)
    T(ax, px0 + (100 - 40) / 140 * pwd, py0 - 6, "中间长度：力量最大", 11.5, "bold", INK, ha="center")
    T(ax, px0 + (174 - 40) / 140 * pwd, py0 + 36, "过长：被动张力\n（僵硬感）", 11.5, color=RED, ha="center")
    T(ax, px0 + (160 - 40) / 140 * pwd, ymap(0.30, 0, 1.1, py0, py0 + pht) + 20, "被动张力", 11.5, "bold", RED, ha="center")
    T(ax, px0 + 6, ymap(0.66, 0, 1.1, py0, py0 + pht), "主动张力", 11.5, "bold", BLUE)
    T(ax, x + 16, y + ph - 12, "应用：拉伸降的是被动张力；力量训练抬的是主动张力曲线。两者都要。", 12, color=TEXT)

    # 力-速度
    x = 20 + pw + gap
    T(ax, x + 16, y + 22, "② 力量 - 速度关系", 15, "bold", INK)
    T(ax, x + 16, y + 44, "拉长时最有力，缩短越快越无力", 12, color=MUTED)
    px0, py0, pwd, pht = x + 72, y + 66, 340, 164
    v = np.linspace(-0.6, 1.0, 400)
    F = np.where(v >= 0, 1 / (1 + v / 0.176), 1 + 0.78 * np.abs(v) / (np.abs(v) + 0.14))
    xz = px0 + (0 - (-0.6)) / 1.6 * pwd
    ax.plot([xz, xz], [py0, py0 + pht], color=GRID, lw=1, ls="--")
    ax.plot([px0, px0 + pwd], [py0 + pht, py0 + pht], color=GRID, lw=1)
    ax.plot([px0 + (vv + 0.6) / 1.6 * pwd for vv in v], [ymap(f, 0, 1.9, py0, py0 + pht) for f in F],
            color=TEAL, lw=2.8, zorder=5)
    T(ax, px0 + 8, py0 + pht + 14, "← 离心（被拉长）", 11.5, color=MUTED)
    T(ax, px0 + pwd - 8, py0 + pht + 14, "向心（缩短）→", 11.5, color=MUTED, ha="right")
    T(ax, xz + 6, py0 + pht + 30, "等长：最大等张力 = 1.0", 11.5, "bold", INK)
    T(ax, px0 + 10, ymap(1.72, 0, 1.9, py0, py0 + pht) + 4, "离心平台 ≈ 1.5–1.8 倍", 11.5, "bold", TEAL)
    T(ax, px0 + pwd - 6, ymap(0.2, 0, 1.9, py0, py0 + pht) - 8, "越快越小", 11.5, "bold", TEAL, ha="right")
    T(ax, x + 16, y + ph - 12, "应用：离心阶段是力量上限，也是损伤高发区（慢放、控制住）。", 12, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-muscle-curves.png")


# ---------------------------------------------------------------- 4 杠杆
def f_levers():
    W, H = 960, 412
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "杠杆三型：人体绝大多数是「费力杠杆」", "费力的代价，换来肢体末端的速度与幅度；力矩 = 力 × 垂直力臂")
    data = [("Ⅰ 类：支点在中间", "例：点头（寰枕关节）", 0.50, 0.22, 0.80, "等臂：既不省力也不费力"),
            ("Ⅱ 类：负荷在中间", "例：提踵（跖骨头为支点）", 0.16, 0.50, 0.86, "省力：力臂 > 阻力臂"),
            ("Ⅲ 类：力在中间", "例：屈肘（肱二头肌）", 0.16, 0.88, 0.32, "费力：力臂 < 阻力臂")]
    pw, gap, y, ph = 293, 20, 74, 324
    for i, (name, ex, f, l, e, note) in enumerate(data):
        x = 20 + i * (pw + gap)
        box(ax, x, y, pw, ph, fc="white", ec=GRID)
        T(ax, x + 14, y + 22, name, 15, "bold", INK)
        T(ax, x + 14, y + 43, ex, 12, color=MUTED)
        bx0, bx1, by = x + 26, x + pw - 26, y + 150
        ax.plot([bx0, bx1], [by, by], color="#6B7280", lw=5, solid_capstyle="round", zorder=3)
        fx, lx, ex_ = bx0 + f * (bx1 - bx0), bx0 + l * (bx1 - bx0), bx0 + e * (bx1 - bx0)
        ax.add_patch(Polygon([(fx - 13, by + 34), (fx + 13, by + 34), (fx, by + 3)], closed=True,
                             fc=INK, ec="none", zorder=4))
        ax.add_patch(Circle((fx, by), 4.5, fc="white", ec=INK, lw=2, zorder=6))
        arrow(ax, (lx, by - 74), (lx, by - 6), AMBER, lw=3.2, ms=17)
        arrow(ax, (ex_, by + 76), (ex_, by + 8), BLUE, lw=3.2, ms=17)
        T(ax, lx, by - 88, "负荷 W", 12.5, "bold", AMBER, ha="center")
        T(ax, ex_, by + 92, "肌力 F", 12.5, "bold", BLUE, ha="center")
        T(ax, fx, by + 52, "支点", 11.5, color=MUTED, ha="center")
        dy = by + 128
        for a, b, c, lab in ((min(fx, ex_), max(fx, ex_), BLUE, "力臂"), (min(fx, lx), max(fx, lx), AMBER, "阻力臂")):
            ax.plot([a, b], [dy, dy], color=c, lw=2.2, zorder=4)
            for xx in (a, b):
                ax.plot([xx, xx], [dy - 5, dy + 5], color=c, lw=2.2, zorder=4)
            T(ax, (a + b) / 2, dy + 15, lab, 11.5, color=c, ha="center")
        T(ax, x + 14, y + ph - 14, note, 13, "bold", INK)
    credit(ax, W, H)
    save(fig, OUT / "dg-levers.png")


# ---------------------------------------------------------------- 5 供能系统
def f_energy():
    W, H = 960, 392
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "三大供能系统：强度决定谁上场，而不是时间",
            "横轴为示意时间刻度；纵轴为各系统对输出功率的贡献（%）。三系统始终同时在跑，只是比例在变")
    x0, x1, y0, y1 = 90, 930, 92, 306
    labels = ["0", "5秒", "10秒", "30秒", "1分", "2分", "5分", "10分", "30分", "1小时+"]
    n = len(labels)
    X = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    zones = [(0, 2, "磷酸原主导", AMBER), (2, 5, "糖酵解主导", RED), (5, 9, "有氧主导", BLUE)]
    for a, b, name, c in zones:
        xa, xb = X[a] - (X[1] - X[0]) / 2 if a else X[0], X[b] + (X[1] - X[0]) / 2 if b < n - 1 else X[n - 1]
        ax.add_patch(Rectangle((xa, y0), xb - xa, y1 - y0, fc=c, alpha=0.07, ec="none", zorder=1))
        T(ax, (xa + xb) / 2, y0 - 14, name, 12.5, "bold", c, ha="center")
    ax.plot([x0, x1], [y1, y1], color="#9CA3AF", lw=1.2)
    for i, lab in enumerate(labels):
        ax.plot([X[i], X[i]], [y1, y1 + 5], color="#9CA3AF", lw=1.2)
        T(ax, X[i], y1 + 18, lab, 11.5, color=MUTED, ha="center")
    T(ax, x0 - 14, y0 - 14, "100", 11, color=MUTED, ha="right")
    T(ax, x0 - 14, y1 - 4, "0", 11, color=MUTED, ha="right")
    curves = [("磷酸原系统（ATP-CP）", [100, 84, 70, 32, 14, 6, 3, 2, 1, 1], AMBER,
               "功率最高，储量只够 6–8 秒"),
              ("糖酵解系统", [2, 36, 52, 66, 62, 38, 16, 8, 4, 2], RED, "产乳酸；1–2 分钟见顶"),
              ("有氧氧化系统", [0, 10, 18, 36, 52, 72, 86, 92, 95, 96], BLUE, "功率低，但几乎无限")]
    for name, vals, c, note in curves:
        pts = [(X[i], ymap(v, 0, 100, y0, y1)) for i, v in enumerate(vals)]
        smooth(ax, pts, c, lw=2.8)
    notes = [(X[2] + 14, y0 + 12, "磷酸原系统：功率最高，储量只够 6–8 秒", AMBER, "left"),
             (X[3] + 8, ymap(84, 0, 100, y0, y1), "糖酵解系统：产乳酸，1–2 分钟见顶", RED, "left"),
             (x1, ymap(60, 0, 100, y0, y1), "有氧氧化系统：功率低，但几乎无限", BLUE, "right")]
    for xx, yy, s, c, ha in notes:
        T(ax, xx, yy, s, 12.5, "bold", c, ha=ha)
    T(ax, 20, H - 18, "读法：冲刺靠磷酸原，1 分钟左右的强度靠糖酵解，拉长的时间靠有氧。间歇训练的意义 = 让有氧系统去「还磷酸原的债」。",
      12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-energy-systems.png")


# ---------------------------------------------------------------- 6 超量恢复
def f_supercomp():
    W, H = 960, 362
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "超量恢复：训练的效果发生在「恢复」里", "反者道之动 —— 消耗 → 恢复 → 超越；下一次训练的时机，决定曲线走向")
    x0, x1, base, amp = 90, 930, 170, 70
    ax.plot([x0, x1], [base, base], color="#9CA3AF", lw=1.2, ls="--")
    T(ax, x0 - 10, base, "原有水平", 11.5, color=MUTED, ha="right")

    def Q(u, lv):
        return (x0 + u * (x1 - x0), base - lv * amp)

    smooth(ax, [Q(0, 0), Q(0.08, 0), Q(0.21, -0.55), Q(0.44, 0.35), Q(0.72, 0.0)], INK, lw=3)
    ax.plot([Q(0.44, 0.35)[0]] * 2, [base, Q(0.44, 0.35)[1]], color="#9CA3AF", lw=1, ls=":")
    T(ax, Q(0.44, 0.35)[0] - 10, Q(0.44, 0.35)[1] - 16, "超量恢复", 11.5, "bold", TEAL, ha="right")
    arrow(ax, Q(0.08, 1.1), Q(0.08, 0.12), RED, lw=2.6, ms=15)
    T(ax, Q(0.08, 1.1)[0], Q(0.08, 1.1)[1] - 12, "训练（负荷）", 12.5, "bold", RED, ha="center")

    tails = [(0.21, [Q(0.21, -0.55), Q(0.40, -1.15), Q(0.70, -0.75)], RED),
             (0.44, [Q(0.44, 0.35), Q(0.60, 0.0), Q(0.80, 0.78), Q(1.0, 0.55)], TEAL),
             (0.72, [Q(0.72, 0.0), Q(0.86, -0.5), Q(1.0, 0.28)], "#9CA3AF")]
    for t, pts, c in tails:
        arrow(ax, (pts[0][0], pts[0][1] - 36), pts[0], c, lw=2.4, ms=14)
        smooth(ax, pts, c, lw=2, ls="--")
    T(ax, Q(0.40, -1.15)[0], Q(0.40, -1.15)[1] + 20, "过早：疲劳叠加 → 水平下降", 12, "bold", RED, ha="center")
    T(ax, x1 - 4, Q(0.80, 0.78)[1] - 18, "适时：在超量之上再加负荷 → 水平上升", 12, "bold", TEAL, ha="right")
    T(ax, x1 - 4, base - 24, "过晚：超量已消退 → 原地踏步", 12, "bold", MUTED, ha="right")
    T(ax, 20, H - 18, "要点：没有恢复就没有训练效果。睡眠、营养、主动恢复都是训练计划的一部分，不是附加项。", 12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-supercompensation.png")


# ---------------------------------------------------------------- 7 组织愈合
def f_healing():
    W, H = 960, 392
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "组织愈合三期与负荷对策", "时间因组织而异（肌腱、韧带重塑可长达一年）；原则不变：按期给负荷，不按日历")
    x0, x1 = 150, 930
    labels = ["0", "3天", "1周", "2周", "3周", "6周", "3月", "6月", "1年+"]
    n = len(labels)
    X = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    for i, lab in enumerate(labels):
        ax.plot([X[i], X[i]], [84, 300], color=GRID, lw=1, zorder=1)
        T(ax, X[i], 72, lab, 11.5, color=MUTED, ha="center")
    rows = [("炎症期", 0.0, 1.7, RED, "红肿热痛 · 清理坏死组织 · 开始出现成纤维细胞", "保护 · 消肿 · 无痛等长收缩"),
            ("增殖期", 1.3, 5.2, AMBER, "新生胶原（Ⅲ 型）与毛细血管 · 组织脆弱", "轻柔加载 · 避免大幅拉伸与冲击"),
            ("重塑期", 4.3, 8.0, GREEN, "胶原 Ⅲ → Ⅰ 型 · 沿应力方向重排 · 强度回升", "渐进力量 · 回到专项负荷")]
    for k, (name, a, b, c, what, load) in enumerate(rows):
        yy = 96 + k * 44
        T(ax, 20, yy + 13, name, 13.5, "bold", INK)
        xa, xb = X[0] + a * (X[1] - X[0]), X[0] + b * (X[1] - X[0])
        ax.add_patch(FancyBboxPatch((xa, yy), xb - xa, 26, boxstyle="round,pad=0,rounding_size=7",
                                    fc=c, alpha=0.22, ec=c, lw=1.6, zorder=3))
        inside = (xb - xa) > len(what) * 12 + 24
        T(ax, xa + 10 if inside else xb + 12, yy + 13, what, 11.5, color=INK if inside else TEXT, zorder=5)
    ly = 250
    T(ax, 20, ly + 14, "允许的负荷", 13.5, "bold", INK)
    segs = [(0.0, 0.25, RED, 0.28, "保护"), (0.25, 0.6, AMBER, 0.42, "轻柔加载"),
            (0.6, 0.88, GREEN, 0.55, "渐进力量"), (0.88, 1.0, GREEN, 0.85, "专项")]
    for a, b, c, al, sname in segs:
        xa, xb = X[0] + a * (X[8] - X[0]), X[0] + b * (X[8] - X[0])
        ax.add_patch(Rectangle((xa, ly), xb - xa, 28, fc=c, alpha=al, ec="white", lw=2, zorder=2))
        T(ax, (xa + xb) / 2, ly + 14, sname, 11.5, "bold", "white" if al > 0.6 else INK, ha="center", zorder=4)
    box(ax, 20, 300, 920, 52, fc=PANEL, ec="none")
    T(ax, 36, 316, "「完全静养」会让愈合后的组织排列杂乱、强度不足；负荷是给胶原指方向的信号。", 12.5, color=TEXT)
    T(ax, 36, 338, "判断标准用 24 小时法则：训练后次日疼痛不加重、肿胀不增加，说明负荷合适。", 12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-tissue-healing.png")


# ---------------------------------------------------------------- 8 康复阶梯
def f_ladder():
    W, H = 960, 384
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "康复阶梯：按标准升级，不按日历", "每一级都有「过关标准」；下一级出问题，常常是上一级没过关")
    steps = [("1 镇痛", "疼痛 ≤ 3/10\n24 小时不加重", RED),
             ("2 活动度", "达到对侧 90% 以上\n关节滑动无受限", AMBER),
             ("3 运动控制", "无痛等长收缩\n动作模式正确", GREEN),
             ("4 力量", "左右对称 ≥ 90%\n全程无痛", TEAL),
             ("5 爆发与速度", "落地、变向无恐惧\n力量速率达标", BLUE),
             ("6 专项与重返", "完成专项训练量\n心理准备就绪", INDIGO)]
    sw, bottom = 140, 318
    for i, (name, crit, c) in enumerate(steps):
        x = 60 + i * sw
        top = bottom - (i + 1) * 30
        ax.add_patch(Rectangle((x, top), sw, bottom - top, fc=c, alpha=0.16, ec=c, lw=1.6, zorder=3))
        ax.add_patch(Rectangle((x, top), sw, 30, fc=c, alpha=0.85, ec="none", zorder=4))
        T(ax, x + sw / 2, top + 15, name, 13, "bold", "white", ha="center", zorder=5)
        T(ax, x + sw / 2, top - 26, crit, 11.5, color=TEXT, ha="center")
        if i < len(steps) - 1:
            arrow(ax, (x + sw + 2, top - 4), (x + sw + 18, top - 4), MUTED, lw=1.6, ms=11)
    T(ax, 60, bottom + 26, "过关才升级；疼痛或肿胀反弹，退回上一级。阶梯可以并进（力量与控制同时练），但不能跳级。", 12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-rehab-ladder.png")


# ---------------------------------------------------------------- 9 关节相邻
def f_jbj():
    W, H = 960, 462
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "关节相邻假说：稳定与活动，自下而上交替",
            "一个关节需要「稳定」，它的邻居就需要「活动」，反之亦然（Cook & Boyle 的 joint-by-joint 思路）")
    h, x0, y0 = 300, 90, 80
    L = body_front(ax, x0, y0, h)
    rows = [("盂肱关节", "活动", L["shR"], BLUE), ("肩胛胸壁", "稳定", L["scapR"], RED),
            ("胸椎", "活动", (x0 + 0.21 * h, y0 + 0.345 * h), BLUE), ("腰椎", "稳定", L["umbilicus"], RED),
            ("髋", "活动", L["hipR"], BLUE), ("膝", "稳定", L["kneeR"], RED),
            ("踝", "活动", L["ankleR"], BLUE), ("足", "稳定", L["toeR"], RED)]
    ys, last = [], -1e9
    for _, _, p, _ in rows:
        yy = max(p[1], last + 36)
        ys.append(yy)
        last = yy
    lx = 400
    for (name, kind, p, c), yy in zip(rows, ys):
        ax.plot([p[0] + 10, lx - 74], [p[1], yy], color=c, lw=1.4, alpha=0.7, zorder=7)
        ax.add_patch(Circle((p[0] + 8, p[1]), 5, fc=c, ec="white", lw=1.5, zorder=8))
        box(ax, lx - 70, yy - 14, 70, 28, fc=c, alpha=0.14 if kind == "稳定" else 0.14, ec="none", r=8)
        T(ax, lx - 35, yy, name, 13, "bold", INK, ha="center", zorder=9)
        T(ax, lx + 10, yy, kind, 12.5, "bold", c)
    nx = 560
    box(ax, nx, y0 - 4, 380, 372, fc=PANEL, ec="none")
    T(ax, nx + 18, y0 + 20, "典型代偿链", 15, "bold", INK)
    items = [("踝背屈不足", "深蹲膝内扣、腰代偿性前屈"),
             ("髋伸展 / 内旋不足", "腰椎代偿旋转 → 腰痛"),
             ("胸椎旋转不足", "颈、腰代偿 → 颈肩痛"),
             ("肩胛控制差", "盂肱关节过度活动 → 肩痛")]
    for k, (a, b) in enumerate(items):
        yy = y0 + 60 + k * 58
        T(ax, nx + 18, yy, f"{k + 1}. {a}", 13, "bold", RED)
        T(ax, nx + 18, yy + 22, f"→ {b}", 12.5, color=TEXT)
    T(ax, nx + 18, y0 + 318, "口诀：喊疼的常是「该稳定的」关节，", 12.5, "bold", INK)
    T(ax, nx + 18, y0 + 340, "出问题的常是邻居「该活动的」关节不活动。", 12.5, "bold", INK)
    credit(ax, W, H)
    save(fig, OUT / "dg-joint-by-joint.png")


# ---------------------------------------------------------------- 10 上下交叉
def _crossed_panel(ax, x, y, title, fh, sw, tight, weak, footer):
    """tight / weak: [(名称, (fx, fy), 'a' 前侧 / 'p' 后侧), ...]；首尾两点连成交叉线。"""
    T(ax, x + 16, y + 22, title, 15, "bold", INK)
    h, x0, y0 = 300, x + 150, y + 62
    L, P = body_side(ax, x0, y0, h, forward_head=fh, sway=sw)
    tp = [P(*p) for _, p, _ in tight]
    wp = [P(*p) for _, p, _ in weak]
    ax.plot([tp[0][0], tp[-1][0]], [tp[0][1], tp[-1][1]], color=RED, lw=1.6, ls="--", alpha=0.6, zorder=7)
    ax.plot([wp[0][0], wp[-1][0]], [wp[0][1], wp[-1][1]], color=BLUE, lw=1.6, ls="--", alpha=0.6, zorder=7)
    for p in tp:
        cross(ax, p)
    for p in wp:
        ring(ax, p)
    for side, col_x, ha in (("a", x + 12, "left"), ("p", x + 438, "right")):
        items = sorted([(P(*p), name, RED, "×") for name, p, sd in tight if sd == side] +
                       [(P(*p), name, BLUE, "○") for name, p, sd in weak if sd == side], key=lambda it: it[0][1])
        ys, last = [], -1e9
        for p, *_ in items:
            yy = max(p[1], last + 22)
            ys.append(yy)
            last = yy
        for (p, name, c, sym), yy in zip(items, ys):
            width = 13 * len(name) + 16
            ex = col_x + width + 4 if side == "a" else col_x - width - 4
            ax.plot([p[0] + (-8 if side == "a" else 8), ex], [p[1], yy], color=c, lw=1, alpha=0.6, zorder=8)
            T(ax, col_x, yy, f"{sym} {name}", 12, color=TEXT, ha=ha, zorder=9)
    T(ax, x + 16, y + 368, footer[0], 12.5, "bold", INK)
    T(ax, x + 16, y + 388, footer[1], 12.5, "bold", INK)


def f_crossed():
    W, H = 960, 492
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "上交叉 / 下交叉综合征（Janda）",
            "× 过紧（缩短、张力高）　○ 被抑制（无力、迟钝）　把同色的点连起来，正好构成一个 X")
    pw, gap, y, ph = 450, 20, 74, 404
    for i in range(2):
        box(ax, 20 + i * (pw + gap), y, pw, ph, fc="white", ec=GRID)
    _crossed_panel(
        ax, 20, y, "上交叉综合征：头前伸 · 圆肩 · 胸后凸", 0.045, 0.0,
        [("枕下肌 · 上斜方肌 · 肩胛提肌", (0.258, 0.238), "p"), ("胸锁乳突肌 · 斜角肌", (0.176, 0.212), "a"),
         ("胸大肌 · 胸小肌", (0.128, 0.335), "a")],
        [("颈深屈肌", (0.15, 0.232), "a"), ("前锯肌", (0.19, 0.39), "p"),
         ("菱形肌 · 中下斜方肌", (0.288, 0.375), "p")],
        ("松开 ×：胸肌、颈后、上斜方肌", "唤醒 ○：颈深屈肌、前锯肌、下斜方肌"))
    _crossed_panel(
        ax, 490, y, "下交叉综合征：骨盆前倾 · 腰前凸增大", 0.0, 1.0,
        [("竖脊肌（腰段）", (0.308, 0.49), "p"), ("髂腰肌 · 阔筋膜张肌", (0.152, 0.565), "a")],
        [("腹肌（腹横肌为主）", (0.112, 0.465), "a"), ("臀大肌 · 臀中肌", (0.35, 0.575), "p")],
        ("松开 ×：髋屈肌、腰段竖脊肌", "唤醒 ○：臀肌、腹肌 → 再整合成髋铰链与单腿稳定"))
    credit(ax, W, H)
    save(fig, OUT / "dg-crossed-syndromes.png")


# ---------------------------------------------------------------- 11 肌筋膜线
def f_fascial():
    W, H = 960, 700
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "解剖列车：12 条肌筋膜线（示意）", "线是「轨道」，附着点是「车站」。看线不看肌：一条线上的肌肉，会在动作里互相借力")
    pw, gap, y, ph = 293, 20, 74, 512
    for i in range(3):
        box(ax, 20 + i * (pw + gap), y, pw, ph, fc="white", ec=GRID)
    C_SBL, C_SFL, C_LL, C_SL, C_DFL, C_ARM_F, C_ARM_B, C_FUNC = RED, AMBER, TEAL, PURPLE, PINK, BLUE, INDIGO, GREEN

    def line(pts, c, lw=3.2, ls="-", stations=True):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=c, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=7)
        if stations:
            for p in pts:
                ax.add_patch(Circle(p, 3.4, fc="white", ec=c, lw=1.6, zorder=8))

    # 前面观
    x = 20
    T(ax, x + 14, y + 22, "前面观", 15, "bold", INK)
    h, x0, y0 = 440, x + 57, y + 54
    F = body_front(ax, x0, y0, h)
    Pf = lambda fx, fy: (x0 + fx * h, y0 + fy * h)  # noqa: E731
    line([F["mastoidR"], F["sternum"], F["xiphoid"], F["umbilicus"], F["pubis"], Pf(0.238, 0.66), F["kneeR"],
          Pf(0.28, 0.86), Pf(0.276, 0.935), F["archR"]], C_SFL)
    line([F["clavR"], F["pecR"], Pf(0.345, 0.36), F["elR"], Pf(0.392, 0.52), F["wrR"], F["handR"]], C_ARM_F)
    line([F["coracoidR"], Pf(0.325, 0.345), Pf(0.352, 0.405), F["elR"], Pf(0.386, 0.53), F["wrR"]], C_ARM_B, lw=2.2, ls=(0, (4, 2)))
    line([Pf(0.30, 0.355), F["sternum"], F["ribsL"], F["obliqL"], Pf(0.17, 0.60), F["addL"]], C_FUNC)
    line([F["occiputR"], Pf(0.125, 0.26), F["ribsL"], F["obliqL"], F["asisR"], F["tflR"], Pf(0.30, 0.70),
          F["latCondR"], Pf(0.278, 0.86), F["archR"], Pf(0.288, 0.985), F["mallLatR"], F["fibHeadR"]], C_SL)

    # 侧面观
    x = 20 + pw + gap
    T(ax, x + 14, y + 22, "侧面观", 15, "bold", INK)
    x0 = x + 57
    S, Ps = body_side(ax, x0, y0, h)
    line([S["brow"], S["vertex"], S["occiput"], Ps(0.27, 0.20), S["upBack"], Ps(0.288, 0.40), S["lowBack"],
          S["sacrum"], Ps(0.265, 0.66), S["kneeBack"], Ps(0.255, 0.86), S["heel"], Ps(0.20, 0.978), S["toe"]], C_SBL)
    line([Ps(0.245, 0.135), Ps(0.215, 0.22), S["ribs"], S["iliac"], Ps(0.20, 0.63), Ps(0.205, 0.70),
          S["latKnee"], Ps(0.232, 0.87), S["latAnkle"], Ps(0.235, 0.965)], C_LL)
    xs, ys = arc_pts((x0 + 0.20 * h, y0 + 0.29 * h), 0.11 * h, 235, 305)
    ax.plot(xs, ys, color=C_DFL, lw=2.2, ls=(0, (4, 2)), zorder=7)  # 膈肌
    line([S["hyoid"], Ps(0.215, 0.25), Ps(0.19, 0.34), Ps(0.212, 0.47), Ps(0.195, 0.57), Ps(0.22, 0.66),
          S["medKnee"], S["medShin"], S["arch"]], C_DFL)
    T(ax, Ps(0.20, 0.47)[0] + 62, Ps(0.20, 0.47)[1], "腰大肌", 11, color=C_DFL, zorder=9)

    # 背面观
    x = 20 + 2 * (pw + gap)
    T(ax, x + 14, y + 22, "背面观", 15, "bold", INK)
    x0 = x + 57
    B = body_front(ax, x0, y0, h)
    Pb = lambda fx, fy: (x0 + fx * h, y0 + fy * h)  # noqa: E731
    line([Pb(0.21, 0.16), Pb(0.222, 0.25), Pb(0.225, 0.40), B["sacrum"], B["hamR"], B["kneeR"], B["calfR"], B["heelR"]], C_SBL)
    line([Pb(0.21, 0.17), Pb(0.26, 0.245), Pb(0.31, 0.30), Pb(0.345, 0.35), B["elR"], Pb(0.388, 0.53), B["wrR"], B["handR"]], C_ARM_B)
    line([B["c7"], B["scapR"], Pb(0.30, 0.29), Pb(0.335, 0.32), Pb(0.36, 0.40), B["elR"], Pb(0.386, 0.53), B["wrR"]], C_ARM_F, lw=2.2, ls=(0, (4, 2)))
    line([B["latR"], Pb(0.26, 0.49), B["sacrum"], B["gluteL"], Pb(0.125, 0.66), Pb(0.118, 0.72), B["latCondL"]], C_FUNC)
    line([B["fibHeadR"], Pb(0.27, 0.62), Pb(0.245, 0.612), Pb(0.22, 0.592), Pb(0.228, 0.45), Pb(0.228, 0.30), B["occiputR"]], C_SL, ls=(0, (5, 3)))

    # 图例
    ly = y + ph + 4
    items = [("后表链", C_SBL), ("前表链", C_SFL), ("体侧链", C_LL), ("螺旋链", C_SL), ("前深线", C_DFL),
             ("手臂线（前 / 后 浅）", C_ARM_F), ("手臂线（前 / 后 深）", C_ARM_B), ("功能线（前 / 后）", C_FUNC)]
    for k, (name, c) in enumerate(items):
        cx = 30 + (k % 4) * 232
        cy = ly + 12 + (k // 4) * 22
        ax.plot([cx, cx + 26], [cy, cy], color=c, lw=3.2, solid_capstyle="round")
        T(ax, cx + 34, cy, name, 12, color=TEXT)
    T(ax, 30, ly + 56, "虚线 = 位置较深或绕到身体另一面。图为简化示意，不代表精确解剖；同侧功能线、手臂线的全部细节见原书。", 11.5, color=MUTED)
    credit(ax, W, H)
    save(fig, OUT / "dg-fascial-lines.png")


# ---------------------------------------------------------------- 12 辨证决策树
def f_decision():
    W, H = 960, 612
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "问题辨证决策树", "先排危险，再定来源，再辨组织，最后选方向；每一步都先问「能不能用动作改变」")
    cx = 480

    def node(x, y, w, h, text, fc="white", ec=INK, size=12.5, weight="bold", tc=INK, **kw):
        box(ax, x - w / 2, y - h / 2, w, h, fc=fc, ec=ec, lw=1.6, r=10, **kw)
        T(ax, x, y, text, size, weight, tc, ha="center")

    node(cx, 86, 180, 40, "疼痛 / 损伤", fc=INK, ec=INK, size=14, tc="white")
    qs = [(cx, 160, "① 有红旗吗？"), (cx, 236, "② 疼痛随负荷、动作变化吗？"),
          (cx, 312, "③ 来源在别处吗？\n查相邻关节 · 近端 · 远端"),
          (cx, 400, "④ 改善活动度后，动作自动变好吗？")]
    for x, y, s in qs:
        node(x, y, 270, 46, s, fc=PANEL)
    for y0, y1 in ((106, 137), (183, 213), (259, 289), (335, 377)):
        arrow(ax, (cx, y0), (cx, y1), MUTED, lw=1.8, ms=12)
    node(840, 160, 200, 56, "转诊：影像 / 医学评估", fc=RED, alpha=0.14, ec=RED, tc=RED)
    elbow(ax, [(cx + 135, 160), (738, 160)], RED)
    T(ax, 700, 150, "有", 12.5, "bold", RED)
    node(840, 236, 200, 64, "想神经病理性 / 中枢敏化 /\n内脏牵涉：疼痛教育 + 分级暴露", fc=PURPLE, alpha=0.12, ec=PURPLE, tc=PURPLE, size=11.5)
    elbow(ax, [(cx + 135, 236), (738, 236)], PURPLE)
    T(ax, 700, 226, "否", 12.5, "bold", PURPLE)
    T(ax, cx + 10, 348, "机械性 → 继续", 12, "bold", TEAL)
    node(140, 400, 210, 56, "活动度不足\n松动 · 拉伸 · 软组织处理", fc=BLUE, alpha=0.12, ec=BLUE, tc=BLUE)
    elbow(ax, [(cx - 135, 400), (247, 400)], BLUE)
    T(ax, 300, 390, "是", 12.5, "bold", BLUE)
    node(840, 400, 210, 56, "控制不足\n稳定 · 力量 · 运动控制", fc=RED, alpha=0.12, ec=RED, tc=RED)
    elbow(ax, [(cx + 135, 400), (733, 400)], RED)
    T(ax, 700, 390, "否", 12.5, "bold", RED)
    node(cx, 486, 620, 46, "⑤ 负荷处方：按组织选工具（肌腱慢速大阻力 · 肌肉渐进力量 · 骨冲击负荷 · 软骨低冲击 · 神经滑动）",
         fc=TEAL, alpha=0.14, ec=TEAL, tc=INK, size=12)
    elbow(ax, [(140, 428), (140, 486), (cx - 314, 486)], MUTED)
    elbow(ax, [(840, 428), (840, 486), (cx + 314, 486)], MUTED)
    box(ax, 20, 528, 920, 56, fc="#EEF2FF", ec=INDIGO, lw=1.4)
    T(ax, 36, 546, "贯穿全程：黄旗（恐惧回避 · 灾难化 · 焦虑）预测慢性化的力度，常大于损伤本身 → 教育 + 分级暴露。", 12.5, "bold", INK)
    T(ax, 36, 568, "红旗速记：鞍区麻木 / 大小便障碍 · 夜间静息痛进行性加重 · 发热或体重下降 · 进行性肌力下降。", 12, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-decision-tree.png")


# ---------------------------------------------------------------- 13 步态周期
def f_gait():
    W, H = 960, 300
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "步态周期（Perry 分期）", "支撑相 62% · 摆动相 38%；两个双腿支撑期各约 10%（0–12% 与 50–62%）")
    x0, x1 = 60, 930
    X = lambda p: x0 + p / 100 * (x1 - x0)  # noqa: E731
    phases = [(0, 12, "承重反应期", TEAL), (12, 31, "支撑相中期", TEAL), (31, 50, "支撑相末期", TEAL),
              (50, 62, "摆动前期", TEAL), (62, 75, "摆动初期", PURPLE), (75, 87, "摆动中期", PURPLE),
              (87, 100, "摆动末期", PURPLE)]
    for a, b, name, c in phases:
        ax.add_patch(Rectangle((X(a), 84), X(b) - X(a), 40, fc=c, alpha=0.22, ec="white", lw=2))
        T(ax, (X(a) + X(b)) / 2, 104, name, 12, "bold", INK, ha="center")
    for a, b in ((0, 12), (50, 62)):
        ax.add_patch(Rectangle((X(a), 84), X(b) - X(a), 8, fc=AMBER, ec="none", zorder=3))
    T(ax, X(6), 70, "双腿支撑", 11, color=AMBER, ha="center")
    T(ax, X(56), 70, "双腿支撑", 11, color=AMBER, ha="center")
    T(ax, X(31), 146, "支撑相 62%", 12.5, "bold", TEAL, ha="center")
    T(ax, X(81), 146, "摆动相 38%", 12.5, "bold", PURPLE, ha="center")
    events = [(0, "足跟触地"), (12, "全足掌着地"), (31, "足跟离地"), (50, "对侧足跟触地"), (62, "足趾离地"),
              (75, "双足相邻"), (87, "胫骨垂直"), (100, "再次触地")]
    for p, s in events:
        ax.plot([X(p), X(p)], [124, 132], color=MUTED, lw=1.2)
        T(ax, min(max(X(p), x0 + 28), x1 - 28), 166, s, 10.5, color=MUTED, ha="center")
    muscles = [(0, 12, "胫前肌\n离心缓冲", TEAL), (12, 31, "臀中肌\n稳住骨盆", TEAL), (31, 50, "小腿三头肌\n离心控制", TEAL),
               (50, 62, "小腿三头肌\n推蹬", TEAL), (62, 75, "髂腰肌\n启动摆动", PURPLE),
               (87, 100, "腘绳肌离心减速\n胫前肌抬起脚尖", PURPLE)]
    for a, b, s, c in muscles:
        ax.add_patch(FancyBboxPatch((X(a) + 2, 196), X(b) - X(a) - 4, 52, boxstyle="round,pad=0,rounding_size=8",
                                    fc=c, alpha=0.10, ec=c, lw=1.3))
        T(ax, (X(a) + X(b)) / 2, 222, s, 11, color=TEXT, ha="center")
    T(ax, 52, 222, "关键肌", 12, "bold", INK, ha="right")
    T(ax, 20, H - 18, "读法：疼痛常出现在「需要离心控制」的阶段（承重反应、摆动末期）。步态分析先看骨盆是否稳、再看膝是否内扣、最后看足踝是否 Clearance（廓清）。",
      12, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-gait-cycle.png")


# ---------------------------------------------------------------- 14 核心气囊
def f_canister():
    W, H = 960, 340
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "核心 = 一个腹内压「气囊」", "顶是膈肌、底是盆底、四周是腹横肌与多裂肌；稳定来自四壁同时、协调地收紧")
    cx, top, bot, rx, ry = 250, 104, 240, 70, 20
    ax.add_patch(Rectangle((cx - rx, top), 2 * rx, bot - top, fc=TEAL, alpha=0.10, ec="none"))
    ax.add_patch(Rectangle((cx - rx, top), 2 * rx, bot - top, fc="none", ec=TEAL, lw=2))
    ax.add_patch(Ellipse((cx, bot), 2 * rx, 2 * ry, fc=TEAL, alpha=0.25, ec=TEAL, lw=2))
    ax.add_patch(Ellipse((cx, top), 2 * rx, 2 * ry, fc=TEAL, alpha=0.40, ec=TEAL, lw=2))
    arrow(ax, (cx, top + 22), (cx, top + 78), TEAL, lw=2.4, ms=14)
    T(ax, cx, top + 96, "吸气：膈肌下沉", 12, "bold", TEAL, ha="center")
    arrow(ax, (cx - rx - 4, (top + bot) / 2), (cx - rx - 40, (top + bot) / 2), INDIGO, lw=2.2, ms=13)
    arrow(ax, (cx + rx + 4, (top + bot) / 2), (cx + rx + 40, (top + bot) / 2), TEAL, lw=2.2, ms=13)
    T(ax, cx, top - 26, "膈肌（顶）", 12.5, "bold", TEAL, ha="center")
    T(ax, cx, bot + 36, "盆底肌（底）", 12.5, "bold", TEAL, ha="center")
    T(ax, cx + rx + 48, (top + bot) / 2 - 10, "腹横肌 · 腹斜肌", 12, "bold", TEAL)
    T(ax, cx + rx + 48, (top + bot) / 2 + 10, "（前侧壁与侧壁）", 11.5, color=MUTED)
    T(ax, cx - rx - 48, (top + bot) / 2 - 10, "多裂肌 · 胸腰筋膜", 12, "bold", INDIGO, ha="right")
    T(ax, cx - rx - 48, (top + bot) / 2 + 10, "（后壁）", 11.5, color=MUTED, ha="right")
    T(ax, cx, H - 24, "四壁同时收紧 → 腹内压升高 → 脊柱从内向外被撑稳", 12.5, "bold", INK, ha="center")
    nx = 560
    box(ax, nx, 80, 380, 236, fc=PANEL, ec="none")
    lines = [("吸气", "膈肌下沉 → 腹内压四壁均匀升高 → 脊柱被从内向外「撑稳」"),
             ("呼气", "膈肌上升、盆底上提 → 压力释放，躯干仍保持对线"),
             ("要点", "稳定来自「时机与协调」，不是把肚子吸紧"),
             ("东方对照", "「气沉丹田」= 膈肌主导呼吸 + 腹内压；\n站桩、太极的「松沉」都建立在这个气压上")]
    yy = 104
    for a, b in lines:
        T(ax, nx + 18, yy, a, 12.5, "bold", INK)
        T(ax, nx + 18, yy + 22, b, 12, color=TEXT)
        yy += 46 + 22 * b.count("\n")
    credit(ax, W, H)
    save(fig, OUT / "dg-core-canister.png")


# ---------------------------------------------------------------- 15 负荷 vs 能力
def f_load():
    W, H = 960, 372
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "损伤的本质：负荷 > 能力", "康复只有两条路 —— 把负荷降下来，把能力提上去；其余都是手段")
    pw, gap, y, ph = 450, 20, 74, 264
    for i in range(2):
        box(ax, 20 + i * (pw + gap), y, pw, ph, fc="white", ec=GRID)
    t = np.linspace(0, 1, 200)

    def panel(x, title, cap, load, capacity, ccap, cload, marks):
        T(ax, x + 16, y + 22, title, 15, "bold", INK)
        px0, py0, pwd, pht = x + 60, y + 60, 360, 168
        ax.plot([px0, px0 + pwd], [py0 + pht, py0 + pht], color=GRID, lw=1.2)
        for arr, c, lw, lab in ((capacity, ccap, 2.8, "组织能力"), (load, cload, 1.8, "负荷")):
            ax.plot([px0 + tt * pwd for tt in t], [ymap(v, 0, 1.25, py0, py0 + pht) for v in arr], color=c, lw=lw, zorder=4)
        ax.plot([px0 + 6, px0 + 30], [py0 + 12] * 2, color=ccap, lw=2.8, solid_capstyle="round", zorder=6)
        T(ax, px0 + 38, py0 + 12, "组织能力", 12, "bold", ccap, zorder=7)
        ax.plot([px0 + 6, px0 + 30], [py0 + 32] * 2, color=cload, lw=1.8, solid_capstyle="round", zorder=6)
        T(ax, px0 + 38, py0 + 32, "负荷", 12, "bold", cload, zorder=7)
        for xx, yy, s, c, dx, dy, ha in marks:
            ax.add_patch(Circle((px0 + xx * pwd, ymap(yy, 0, 1.25, py0, py0 + pht)), 6, fc=c, ec="white", lw=1.6, zorder=7))
            T(ax, px0 + xx * pwd + dx, ymap(yy, 0, 1.25, py0, py0 + pht) + dy, s, 11.5, "bold", c, ha=ha, zorder=8)
        T(ax, x + 16, y + ph - 14, cap, 12, color=TEXT)

    spike = 0.55 + 0.12 * np.sin(9 * t) + 0.05 * np.sin(31 * t)
    spike = np.where((t > 0.52) & (t < 0.62), spike + 0.42, spike)
    cap1 = 0.62 + 0.10 * t
    panel(20, "① 训练量骤增 → 损伤", "负荷冲破了能力上限（跑量翻倍、新动作、新鞋）", spike, cap1, TEAL, AMBER,
          [(0.57, 1.03, "负荷 > 能力 → 损伤", RED, 10, -16, "left")])
    load2 = np.where(t < 0.2, 0.78 + 0.05 * np.sin(19 * t), 0.30 + 0.07 * np.sin(15 * t) + 0.22 * np.clip((t - 0.3), 0, 0.7))
    cap2 = 0.50 + 0.03 * t + 0.45 * np.clip((t - 0.15) / 0.85, 0, 1) ** 1.2
    panel(490, "② 康复：降负荷 + 提能力", "先减到能力以下（可耐受），再一点点抬高能力，让负荷重新被「接住」", load2, cap2, TEAL, AMBER,
          [(0.17, 0.30, "降负荷", BLUE, 10, -10, "left"), (0.95, 0.955, "能力提升 → 重返", TEAL, -14, 36, "right")])
    credit(ax, W, H)
    save(fig, OUT / "dg-load-vs-capacity.png")


# ---------------------------------------------------------------- 16 阴阳
def f_yinyang():
    W, H = 960, 340
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "阴阳：一对互补的矛盾，运动科学里到处都是", "「万物负阴而抱阳，冲气以为和」——《道德经》第四十二章")
    cx, cy, R = 120, 196, 92
    ax.add_patch(Circle((cx, cy), R, fc="white", ec=INK, lw=2))
    wedge(ax, (cx, cy), R, 90, 270, fc=INK, ec="none")
    ax.add_patch(Circle((cx, cy - R / 2), R / 2, fc=INK, ec="none"))
    ax.add_patch(Circle((cx, cy + R / 2), R / 2, fc="white", ec="none"))
    ax.add_patch(Circle((cx, cy - R / 2), R / 9, fc="white", ec="none"))
    ax.add_patch(Circle((cx, cy + R / 2), R / 9, fc=INK, ec="none"))
    ax.add_patch(Circle((cx, cy), R, fc="none", ec=INK, lw=2))
    T(ax, cx - 46, cy, "阴", 20, "bold", "white", ha="center")
    T(ax, cx + 46, cy, "阳", 20, "bold", INK, ha="center")
    pairs = [("阴", "阳", "运动科学里的对应"), ("静 · 柔 · 藏", "动 · 刚 · 发", "稳定 / 活动　·　松 / 紧"),
             ("受控拉长", "发力缩短", "离心 / 向心　·　退让 / 爆发"),
             ("恢复 · 蓄", "负荷 · 出", "恢复期 / 训练期　·　超量恢复的另一半"),
             ("屈 · 内", "伸 · 外", "前表链 / 后表链　·　核心 / 四肢")]
    colx = [290, 470, 660]
    for k, (a, b, c) in enumerate(pairs):
        yy = 92 + k * 50
        T(ax, colx[0], yy, a, 13, "bold" if k == 0 else "normal", INK)
        arrow(ax, (colx[1] - 16, yy), (colx[1] + 16, yy), MUTED, lw=1.8, ms=11)
        ax.add_patch(FancyArrowPatch((colx[1] + 16, yy), (colx[1] - 16, yy), arrowstyle="-|>", mutation_scale=11,
                                     color=MUTED, lw=1.8, shrinkA=0, shrinkB=0, zorder=5))
        T(ax, colx[1] + 30, yy, b, 13, "bold" if k == 0 else "normal", INK)
        T(ax, colx[2], yy, c, 12.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-yinyang-pairs.png")


# ---------------------------------------------------------------- 17 等长剂量地图
def f_iso_dose():
    W, H = 980, 486
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "等长训练的剂量地图：强度 × 时间 → 不同的适应",
            "同一个动作，改强度与时间，练到的是完全不同的东西；气泡旁为研究常用方案")
    x0, y0, pw, ph = 96, 96, 556, 306
    L0, L1 = np.log10(3.0), np.log10(300.0)

    def yl(v):
        return y0 + ph - (np.log10(v) - L0) / (L1 - L0) * ph

    def xl(v):
        return x0 + (v - 15) / 85.0 * pw

    for a, b, c, lab in ((15, 45, "#EAF3F8", "低强度"), (45, 70, "#FDF6E6", "中强度"),
                         (70, 100, "#FBEDEA", "高强度")):
        ax.add_patch(Rectangle((xl(a), y0), xl(b) - xl(a), ph, fc=c, ec="none", zorder=0))
        T(ax, (xl(a) + xl(b)) / 2, y0 + ph + 15, lab, 11.5, "bold", MUTED, ha="center")
    for v in (20, 40, 60, 80, 100):
        ax.plot([xl(v)] * 2, [y0, y0 + ph], color="white", lw=1.0, zorder=1)
        T(ax, xl(v), y0 + ph + 31, f"{v}%", 10.5, color=MUTED, ha="center")
    for v in (3, 10, 30, 60, 120, 300):
        ax.plot([x0, x0 + pw], [yl(v)] * 2, color="white", lw=1.0, zorder=1)
        lab = f"{v} 秒" if v < 60 else f"{v // 60} 分钟"
        T(ax, x0 - 10, yl(v), lab, 10.5, color=MUTED, ha="right")
    ax.add_patch(Rectangle((x0, y0), pw, ph, fc="none", ec=GRID, lw=1.2, zorder=2))
    T(ax, x0 + pw / 2, y0 + ph + 50, "强度（% MVC）", 12.5, "bold", INK, ha="center")
    T(ax, 24, y0 + ph / 2, "单次持续时间", 12.5, "bold", INK, ha="center", rotation=90)

    pts = [(28, 240, "姿势控制", "20–40% · 1–5 分钟", TEAL, 16, -4, "left"),
           (40, 105, "降压", "30–50% · 2 分钟 × 4 组", BLUE, 16, -4, "left"),
           (52, 34, "力量耐力", "50–70% · 20–45 秒", GREEN, -16, -4, "right"),
           (70, 40, "镇痛", "约 70% · 30–45 秒 × 4–5", RED, 16, -4, "left"),
           (80, 18, "肌腱刚度", "70–85% · 10–30 秒 · ≥12 周", PURPLE, 16, -4, "left"),
           (90, 4.6, "最大力量", "80–90% · 3–5 秒", AMBER, 16, 2, "left")]
    for vx, vy, name, dose, c, dx, dy, ha in pts:
        X, Y = xl(vx), yl(vy)
        ax.add_patch(Circle((X, Y), 10, fc=c, ec="white", lw=2, zorder=6))
        T(ax, X + dx, Y + dy - 9, name, 13, "bold", c, ha=ha, zorder=7)
        T(ax, X + dx, Y + dy + 9, dose, 11, color=TEXT, ha=ha, zorder=7)
    credit(ax, W, H)
    save(fig, OUT / "dg-isometric-dose.png")


# ---------------------------------------------------------------- 18 五种运动降压
def f_bp():
    W, H = 960, 520
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "五种运动的降压幅度：等长训练排第一",
            "Edwards 2023 · 270 项 RCT · 15,827 人 · 358 个效应量；数值为安静血压下降的绝对值")
    x0, y0, pw, rowh = 148, 96, 470, 58
    rows = [("等长训练", 8.24, 4.00, "98.3%"), ("组合训练", 6.04, 2.54, "75.7%"),
            ("动态抗阻", 4.55, 3.04, "46.1%"), ("有氧", 4.49, 2.53, "40.5%"),
            ("HIIT", 4.08, 2.50, "39.4%")]

    def bw(v):
        return v / 9.0 * pw

    for i, (name, s, d, sucra) in enumerate(rows):
        y = y0 + i * rowh
        T(ax, x0 - 14, y + 12, name, 13.5, "bold", INK, ha="right")
        ax.add_patch(Rectangle((x0, y), bw(s), 18, fc=BLUE, ec="none", zorder=3))
        ax.add_patch(Rectangle((x0, y + 21), bw(d), 14, fc=TEAL, ec="none", zorder=3))
        T(ax, x0 + bw(s) + 8, y + 9, f"−{s:.2f}", 11.5, "bold", BLUE)
        T(ax, x0 + bw(d) + 8, y + 28, f"−{d:.2f}", 11, color=TEAL)
        T(ax, 664, y + 14, sucra, 11.5, color=MUTED)
    ax.plot([x0, x0], [y0 - 8, y0 + 4 * rowh + 36], color=GRID, lw=1.2)
    for v in (0, 3, 6, 9):
        ax.plot([x0 + bw(v)] * 2, [y0 + 4 * rowh + 38, y0 + 4 * rowh + 44], color=MUTED, lw=1)
        T(ax, x0 + bw(v), y0 + 4 * rowh + 56, f"{v}", 10.5, color=MUTED, ha="center")
    T(ax, x0 + pw / 2, y0 + 4 * rowh + 76, "收缩压 / 舒张压下降幅度（mmHg）", 12, color=MUTED, ha="center")

    ax.add_patch(Rectangle((664, y0 - 46), 26, 10, fc=BLUE, ec="none"))
    T(ax, 696, y0 - 41, "收缩压", 11.5, color=TEXT)
    ax.add_patch(Rectangle((756, y0 - 46), 26, 10, fc=TEAL, ec="none"))
    T(ax, 788, y0 - 41, "舒张压", 11.5, color=TEXT)
    T(ax, 664, y0 - 22, "收缩压 SUCRA", 11, "bold", MUTED)

    box(ax, 20, H - 92, W - 40, 72, fc="#F6F8FA", ec=GRID)
    T(ax, 36, H - 72, "亚型：靠墙静蹲对收缩压最优（SUCRA 90.4%，MD 10.47 mmHg，95% CI 6.3–14.8）；跑步对舒张压最优（91.3%）。", 11.5)
    T(ax, 36, H - 52, "高血压人群的降幅更大。五组对比均 p<0.001。数字来自摘要，未逐字读 PDF。", 11.5, color=MUTED)
    T(ax, 36, H - 32, "启示：低强度、长时间、可坚持的等长，降压效率高于「更累」的 HIIT。", 11.5, "bold", INK)
    credit(ax, W, H)
    save(fig, OUT / "dg-bp-comparison.png")


# ---------------------------------------------------------------- 19 肌腱刚度
def f_tendon():
    W, H = 960, 404
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "肌腱刚度：强度比「练法」更重要",
            "左：Bohm 2015（27 项研究 / 37 个干预 / N=264）；右：Lazarczuk 2022（61 项研究）")
    box(ax, 20, 74, 436, 296, fc="white", ec=GRID)
    T(ax, 36, 96, "① 强度决定刚度增益", 14, "bold", INK)
    base, ph, bw_ = 318, 170, 66
    for i, (lab, v, c) in enumerate([("低强度", 0.04, MUTED), ("全部研究", 0.70, BLUE), ("高强度", 0.90, RED)]):
        x = 68 + i * 128
        h = v * ph
        ax.add_patch(Rectangle((x, base - h), bw_, h, fc=c, ec="none", zorder=3))
        T(ax, x + bw_ / 2, base - h - 14, f"{v:.2f}", 12.5, "bold", c, ha="center")
        T(ax, x + bw_ / 2, base + 16, lab, 12, color=TEXT, ha="center")
    ax.plot([48, 428], [base, base], color=GRID, lw=1.2)
    T(ax, 36, 350, "效应量 ES；高强度 = >70% MVC 或 >70% 1RM", 11, color=MUTED)

    box(ax, 476, 74, 464, 296, fc="white", ec=GRID)
    T(ax, 492, 96, "② 训练类型 vs 结局指标", 14, "bold", INK)
    cats = [("刚度", 0.80, 0.49), ("模量", 0.90, 0.00), ("横截面积", 0.23, 0.00)]
    for g, (cat, a, b) in enumerate(cats):
        xg = 528 + g * 132
        for j, (v, c) in enumerate(((a, INDIGO), (b, AMBER))):
            h = max(v, 0.0) * ph
            ax.add_patch(Rectangle((xg + j * 40, base - h), 34, h, fc=c, ec="none", zorder=3))
            lab = f"{v:.2f}" if v > 0 else "≈0"
            T(ax, xg + j * 40 + 17, base - h - 13, lab, 11.5, "bold", c, ha="center")
        T(ax, xg + 37, base + 16, cat, 12, color=TEXT, ha="center")
    ax.plot([508, 928], [base, base], color=GRID, lw=1.2)
    ax.add_patch(Rectangle((700, 108), 22, 10, fc=INDIGO, ec="none"))
    T(ax, 728, 113, "抗阻", 11.5, color=TEXT)
    ax.add_patch(Rectangle((786, 108), 22, 10, fc=AMBER, ec="none"))
    T(ax, 814, 113, "弹跳", 11.5, color=TEXT)
    T(ax, 492, 350, "弹跳对模量与横截面积无变化；等长对刚度同样有效（Bohm：0.70）", 11, color=MUTED)
    credit(ax, W, H)
    save(fig, OUT / "dg-tendon-stiffness.png")


# ---------------------------------------------------------------- 20 站桩检查点
def f_zz_check():
    W, H = 960, 528
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "站桩检查点：从头顶到足弓",
            "侧面（左）与正面（右）；编号对应右侧清单，红点为最常见的错误位置")
    L, _ = body_side(ax, 64, 84, 356)
    F = body_front(ax, 322, 84, 356)
    ax.plot([L["ear"][0]] * 2, [72, 468], color=BLUE, lw=1.1, ls=(0, (5, 4)), zorder=6, alpha=0.45)
    for a, b in (("shR", "shL"), ("kneeR", "kneeL")):
        y = F[a][1]
        ax.plot([F[a][0] - 26, F[b][0] + 26], [y] * 2, color=BLUE, lw=1.1, ls=(0, (4, 4)),
                alpha=0.45, zorder=6)

    side_pts = [(1, L["vertex"], -18, -12, "right"), (2, L["ear"], -18, 10, "right"),
                (3, L["sh"], -18, -6, "right"), (4, L["el"], -18, 8, "right"),
                (5, L["lowBack"], 14, -4, "left"), (6, L["hip"], 14, 10, "left"),
                (7, L["knee"], -18, 6, "right"), (8, L["arch"], -20, 10, "right")]
    for n, p, dx, dy, ha in side_pts:
        ax.add_patch(Circle(p, 9.5, fc="white", ec=RED, lw=2, zorder=8))
        T(ax, p[0], p[1], str(n), 10.5, "bold", RED, ha="center", va="center", zorder=9)
    for n, p in ((3, F["shR"]), (5, F["asisR"]), (7, F["kneeR"]), (8, F["archR"])):
        ax.add_patch(Circle(p, 9.5, fc="white", ec=RED, lw=2, zorder=8))
        T(ax, p[0], p[1], str(n), 10.5, "bold", RED, ha="center", va="center", zorder=9)
    T(ax, 100, 500, "侧面观", 12.5, "bold", INK, ha="center")
    T(ax, 400, 500, "正面观", 12.5, "bold", INK, ha="center")
    T(ax, 100, 517, "蓝线为垂线", 10.5, color=BLUE, ha="center")
    T(ax, 400, 517, "虚线为左右水平参照", 10.5, color=BLUE, ha="center")

    items = [("1", "头顶", "如绳吊系，下颌微收，不仰头"),
             ("2", "耳垂", "落在垂线上，不头前伸"),
             ("3", "肩峰", "沉肩，肩峰远离耳朵"),
             ("4", "肘", "坠肘，肘尖朝下略外撑"),
             ("5", "腰", "松腰，不前凸也不塌腰"),
             ("6", "胯", "落胯，似坐高凳、似坐非坐"),
             ("7", "膝", "半屈 10–20°，不超过脚尖"),
             ("8", "足弓", "五趾抓地，足弓不塌")]
    for i, (n, k, d) in enumerate(items):
        y = 96 + i * 44
        ax.add_patch(Circle((566, y), 10, fc="white", ec=RED, lw=1.8, zorder=6))
        T(ax, 566, y, n, 10.5, "bold", RED, ha="center", va="center", zorder=7)
        T(ax, 588, y - 7, k, 12.5, "bold", INK)
        T(ax, 588, y + 9, d, 11, color=MUTED)
    box(ax, 546, 442, 398, 56, fc="#FBEDEA", ec=RED, lw=1.0)
    T(ax, 560, 458, "四个最常见的错误", 11.5, "bold", RED)
    T(ax, 560, 476, "仰头 · 耸肩 · 塌腰 · 跪膝", 11.5, color=TEXT)
    credit(ax, W, H)
    save(fig, OUT / "dg-zhanzhuang-checkpoints.png")


# ---------------------------------------------------------------- 21 八部金刚功
def f_jingang():
    W, H = 980, 512
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "八部金刚功：八节名称与主要动作方向",
            "只标名称与方向，不画动作细节 —— 逐节动作分解见正文 10.4.2，本图不做动作还原")
    data = [("1", "双手插顶利三焦", "向上插 → 分掌下展", RED),
            ("2", "手足前后固肾腰", "开步 → 插掌 → 前屈后合", AMBER),
            ("3", "调理脾肤需单举", "单臂上举 · 侧向伸展", GREEN),
            ("4", "左肝右肺如射雕", "转身开弓 · 水平外展", TEAL),
            ("5", "回头望足去心疾", "转头回望 · 躯干前屈", BLUE),
            ("6", "五劳七伤向后瞧", "向后看 · 轻度后伸", INDIGO),
            ("7", "凤凰展翅周身力", "双臂展开 · 肩胛后缩", PURPLE),
            ("8", "两足顿顿饮嗜消", "顿足 · 下肢缓冲", PINK)]
    cw, ch, gap = 226, 158, 14
    for i, (n, name, direc, c) in enumerate(data):
        col, row = i % 4, i // 4
        x = 20 + col * (cw + gap)
        y = 76 + row * (ch + 18)
        box(ax, x, y, cw, ch, fc="white", ec=GRID)
        ax.add_patch(Rectangle((x, y), 6, ch, fc=c, ec="none", zorder=3))
        ax.add_patch(Circle((x + 32, y + 30), 16, fc=c, ec="none", zorder=4))
        T(ax, x + 32, y + 30, n, 13, "bold", "white", ha="center", va="center", zorder=5)
        T(ax, x + 58, y + 30, f"第 {n} 部", 12, color=MUTED)
        T(ax, x + 18, y + 70, name, 13.5, "bold", INK)
        T(ax, x + 18, y + 96, "方向", 10.5, color=MUTED)
        T(ax, x + 18, y + 116, direc, 11.5, color=TEXT)
        T(ax, x + 18, y + 140, "第 1–2 部两来源一致" if i < 2 else "动作分解见 10.4.2",
          10.5, color=c if i < 2 else MUTED)
    box(ax, 20, H - 92, W - 40, 58, fc="#F6F8FA", ec=GRID)
    T(ax, 36, H - 73, "源流：张至顺（米晶子）道长所传；整理本《八部金刚功 八部长寿功》，中医古籍出版社 2021-09。", 11.5)
    T(ax, 36, H - 52, "动作序列参考张至顺道长带练视频（BV1cv4y147kE）及网络整理稿。", 11.5, color=MUTED)
    credit(ax, W, H)
    save(fig, OUT / "dg-jingang-8.png")


# ---------------------------------------------------------------- 22 三者关系
def f_three_tools():
    W, H = 960, 462
    fig, ax = canvas(W, H)
    heading(ax, 20, 26, "三种练习的定位：强度 × 单次持续时间",
            "等长练「能力」，站桩练「控制」，八部金刚功练「流动」—— 三者互补，不互相替代")
    x0, y0, pw, ph = 96, 88, 660, 288

    def X(v):
        return x0 + v * pw

    def Y(v):
        return y0 + ph - v * ph

    ax.add_patch(Rectangle((x0, y0), pw, ph, fc="#FCFCFD", ec=GRID, lw=1.2, zorder=0))
    for v in (0.25, 0.5, 0.75):
        ax.plot([X(v)] * 2, [y0, y0 + ph], color=GRID, lw=0.8, ls=(0, (3, 4)), zorder=1)
        ax.plot([x0, x0 + pw], [Y(v)] * 2, color=GRID, lw=0.8, ls=(0, (3, 4)), zorder=1)
    T(ax, x0 + pw / 2, y0 + ph + 30, "强度（低 → 高）", 12.5, "bold", INK, ha="center")
    T(ax, 26, y0 + ph / 2, "单次持续时间（短 → 长）", 12.5, "bold", INK, ha="center", rotation=90)

    regs = [(0.20, 0.84, 0.28, 0.20, "站桩", "低强度 · 3–30 分钟\n姿势控制 · 呼吸 · 觉察", TEAL),
            (0.20, 0.50, 0.28, 0.24, "八部金刚功", "低强度 · 10–20 分钟\n活动度 · 节律 · 平衡", AMBER),
            (0.68, 0.42, 0.40, 0.50, "等长训练", "中高强度 · 3 秒–2 分钟\n力量 · 刚度 · 降压", BLUE)]
    for cx, cy, w, h, name, desc, c in regs:
        ax.add_patch(Ellipse((X(cx), Y(cy)), w * pw, h * ph, fc=c, alpha=0.16, ec=c, lw=1.6, zorder=3))
        T(ax, X(cx), Y(cy) - 10, name, 15, "bold", c, ha="center", zorder=4)
        T(ax, X(cx), Y(cy) + 16, desc, 11, color=TEXT, ha="center", zorder=4)

    ax.add_patch(Rectangle((788, 96), 22, 10, fc=TEAL, ec="none"))
    T(ax, 818, 101, "恢复日 / 日常", 11.5, color=TEXT)
    ax.add_patch(Rectangle((788, 124), 22, 10, fc=AMBER, ec="none"))
    T(ax, 818, 129, "维持期 / 活动度", 11.5, color=TEXT)
    ax.add_patch(Rectangle((788, 152), 22, 10, fc=BLUE, ec="none"))
    T(ax, 818, 157, "力量期 / 康复期", 11.5, color=TEXT)
    T(ax, 788, 196, "编排原则", 12, "bold", INK)
    for i, s in enumerate(["① 高强度等长与站桩不同日", "② 高强度日之间隔 48 小时", "③ 一周下肢等长 15–25 分钟"]):
        T(ax, 788, 218 + i * 20, s, 11, color=MUTED)
    credit(ax, W, H)
    save(fig, OUT / "dg-three-tools.png")


FIGURES = {"planes": f_planes, "arthro": f_arthro, "curves": f_curves, "levers": f_levers,
           "energy": f_energy, "supercomp": f_supercomp, "healing": f_healing, "ladder": f_ladder,
           "jbj": f_jbj, "crossed": f_crossed, "fascial": f_fascial, "decision": f_decision,
           "gait": f_gait, "canister": f_canister, "load": f_load, "yinyang": f_yinyang,
           "isodose": f_iso_dose, "bp": f_bp, "tendon": f_tendon,
           "zzcheck": f_zz_check, "jingang": f_jingang, "threetools": f_three_tools}

if __name__ == "__main__":
    pat = sys.argv[1] if len(sys.argv) > 1 else ""
    for name, fn in FIGURES.items():
        if pat and pat not in name:
            continue
        fn()
        print("ok", name)
