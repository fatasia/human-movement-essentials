# -*- coding: utf-8 -*-
"""示意图公共样式与绘图工具（逻辑像素坐标，y 轴向下）。"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch,  # noqa: E402
                                FancyBboxPatch, PathPatch, Polygon, Rectangle, Wedge)
from matplotlib.path import Path  # noqa: E402

matplotlib.rcParams["axes.unicode_minus"] = False
_CANDIDATES = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC",
               "Hiragino Sans GB", "SimHei", "WenQuanYi Micro Hei"]
matplotlib.rcParams["font.family"] = ["sans-serif"]
matplotlib.rcParams["font.sans-serif"] = [
    f for f in _CANDIDATES if f in {x.name for x in matplotlib.font_manager.fontManager.ttflist}
] or _CANDIDATES[:1]

DPI, SCALE = 96, 2
INK, TEXT, MUTED, GRID, PANEL = "#1F2A44", "#374151", "#6B7280", "#E5E7EB", "#F6F8FA"
PAL = ["#E4572E", "#F2A516", "#5C9E31", "#1F9E89", "#2E86AB", "#5E60CE", "#9B5DE5", "#D81E5B", "#7A6A5A"]
RED, AMBER, GREEN, TEAL, BLUE, INDIGO, PURPLE, PINK, BROWN = PAL
BODY = "#E9EBEF"


def px(size):
    """逻辑像素 -> 点。"""
    return size * 0.75


def canvas(w, h):
    fig = plt.figure(figsize=(w / DPI, h / DPI), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def save(fig, path):
    fig.savefig(path, dpi=DPI * SCALE, facecolor="white")
    plt.close(fig)


def T(ax, x, y, s, size=13, weight="normal", color=TEXT, ha="left", va="center", **kw):
    return ax.text(x, y, s, fontsize=px(size), fontweight=weight, color=color, ha=ha, va=va, **kw)


def heading(ax, x, y, s, sub=None):
    T(ax, x, y, s, size=17, weight="bold", color=INK)
    if sub:
        T(ax, x, y + 25, sub, size=12.5, color=MUTED)


def credit(ax, w, h, s="自绘示意图"):
    T(ax, w - 12, h - 11, s, size=10.5, color="#9CA3AF", ha="right")


def box(ax, x, y, w, h, fc="white", ec=GRID, lw=1.2, r=10, **kw):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, **kw)
    ax.add_patch(p)
    return p


def arrow(ax, p0, p1, color=TEXT, lw=2, rad=0.0, ms=13, ls="-", alpha=1, z=5):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, ls=ls,
                        alpha=alpha, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}", zorder=z)
    ax.add_patch(a)
    return a


def elbow(ax, pts, color=TEXT, lw=1.8, ms=12, ls="-", z=4):
    path = Path(pts, [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1))
    ax.add_patch(FancyArrowPatch(path=path, arrowstyle="-|>", mutation_scale=ms, color=color,
                                 lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=z))


def catmull(points, closed=True):
    """过给定点的平滑曲线（Catmull-Rom 转三次贝塞尔）。"""
    P = [np.array(p, float) for p in points]
    n = len(P)
    verts, codes = [], []
    seg = n if closed else n - 1
    for i in range(seg):
        p0 = P[(i - 1) % n] if closed else P[max(i - 1, 0)]
        p1, p2 = P[i % n], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if closed else P[min(i + 2, n - 1)]
        if i == 0:
            verts.append(p1)
            codes.append(Path.MOVETO)
        verts += [p1 + (p2 - p0) / 6.0, p2 - (p3 - p1) / 6.0, p2]
        codes += [Path.CURVE4] * 3
    if closed:
        verts.append((0, 0))
        codes.append(Path.CLOSEPOLY)
    return Path(verts, codes)


def arc_pts(c, R, a0, a1, n=80):
    """屏幕坐标下的圆弧点（角度按视觉逆时针，y 向下）。"""
    t = np.radians(np.linspace(a0, a1, n))
    return c[0] + R * np.cos(t), c[1] - R * np.sin(t)


def wedge(ax, c, r, phi1, phi2, **kw):
    """屏幕坐标的扇形（phi 为视觉角度，逆时针）。"""
    ax.add_patch(Wedge(c, r, -phi2, -phi1, **kw))


def cross(ax, c, s=7, color=RED, lw=2.6, z=9):
    x, y = c
    ax.plot([x - s, x + s], [y - s, y + s], color=color, lw=lw, solid_capstyle="round", zorder=z)
    ax.plot([x - s, x + s], [y + s, y - s], color=color, lw=lw, solid_capstyle="round", zorder=z)


def ring(ax, c, r=6.5, color=BLUE, lw=2.6, z=9):
    ax.add_patch(Circle(c, r, fc="white", ec=color, lw=lw, zorder=z))


# ---------------------------------------------------------------- 人形
def body_front(ax, x0, y0, h, fill=BODY):
    """正面人形，(x0, y0) 为外接框左上角，高 h。返回关键点（绝对坐标）。"""
    P = lambda fx, fy: (x0 + fx * h, y0 + fy * h)  # noqa: E731
    torso = [P(0.165, 0.222), P(0.085, 0.262), P(0.112, 0.33), P(0.138, 0.47), P(0.105, 0.575),
             P(0.21, 0.618), P(0.315, 0.575), P(0.282, 0.47), P(0.308, 0.33), P(0.335, 0.262), P(0.255, 0.222)]
    limbs = [(P(0.21, 0.19), P(0.21, 0.245), 0.072),
             (P(0.085, 0.28), P(0.04, 0.445), 0.075), (P(0.04, 0.445), P(0.025, 0.605), 0.06),
             (P(0.335, 0.28), P(0.38, 0.445), 0.075), (P(0.38, 0.445), P(0.395, 0.605), 0.06),
             (P(0.165, 0.58), P(0.165, 0.77), 0.105), (P(0.165, 0.77), P(0.165, 0.945), 0.082),
             (P(0.255, 0.58), P(0.255, 0.77), 0.105), (P(0.255, 0.77), P(0.255, 0.945), 0.082)]
    for a, b, w in limbs:
        ax.plot([a[0], b[0]], [a[1], b[1]], lw=w * h, solid_capstyle="round", color=fill, zorder=2)
    ax.add_patch(PathPatch(catmull(torso), fc=fill, ec="none", zorder=3))
    ax.add_patch(Ellipse(P(0.21, 0.098), 0.17 * h, 0.2 * h, fc=fill, ec="none", zorder=4))
    for fx, ang in ((0.02, 8), (0.40, -8), (0.148, 12), (0.272, -12)):
        ax.add_patch(Ellipse(P(fx, 0.65 if fx in (0.02, 0.40) else 0.968), 0.052 * h, 0.08 * h, angle=ang,
                             fc=fill, ec="none", zorder=2))
    L = {k: P(*v) for k, v in {
        "head": (0.21, 0.098), "neck": (0.21, 0.225), "sternum": (0.21, 0.30), "xiphoid": (0.21, 0.40),
        "umbilicus": (0.21, 0.465), "pubis": (0.21, 0.60), "occiputR": (0.245, 0.14), "occiputL": (0.175, 0.14),
        "mastoidR": (0.262, 0.175), "mastoidL": (0.158, 0.175),
        "clavR": (0.275, 0.25), "coracoidR": (0.295, 0.275), "pecR": (0.295, 0.325), "latR": (0.305, 0.36),
        "clavL": (0.145, 0.25), "coracoidL": (0.125, 0.275), "pecL": (0.125, 0.325), "latL": (0.115, 0.36),
        "shR": (0.335, 0.28), "elR": (0.38, 0.445), "wrR": (0.395, 0.605), "handR": (0.397, 0.655),
        "shL": (0.085, 0.28), "elL": (0.04, 0.445), "wrL": (0.025, 0.605), "handL": (0.023, 0.655),
        "scapR": (0.275, 0.305), "scapL": (0.145, 0.305), "c7": (0.21, 0.27), "sacrum": (0.21, 0.59),
        "ribsR": (0.30, 0.39), "ribsL": (0.12, 0.39), "obliqR": (0.285, 0.47), "obliqL": (0.135, 0.47),
        "isisR": (0.305, 0.60), "isisL": (0.115, 0.60), "gluteR": (0.26, 0.625), "gluteL": (0.16, 0.625),
        "asisR": (0.305, 0.56), "asisL": (0.115, 0.56), "tflR": (0.305, 0.63), "tflL": (0.115, 0.63),
        "addR": (0.235, 0.66), "addL": (0.185, 0.66), "hamR": (0.255, 0.69), "hamL": (0.165, 0.69),
        "calfR": (0.255, 0.86), "calfL": (0.165, 0.86), "heelR": (0.255, 0.962), "heelL": (0.165, 0.962),
        "hipR": (0.255, 0.58), "hipL": (0.165, 0.58), "kneeR": (0.255, 0.77), "kneeL": (0.165, 0.77),
        "fibHeadR": (0.286, 0.775), "fibHeadL": (0.134, 0.775), "latCondR": (0.286, 0.775), "latCondL": (0.134, 0.775),
        "ankleR": (0.255, 0.945), "ankleL": (0.165, 0.945), "mallLatR": (0.288, 0.94), "mallLatL": (0.132, 0.94),
        "toeR": (0.295, 0.975), "toeL": (0.125, 0.975), "archR": (0.225, 0.972), "archL": (0.195, 0.972),
    }.items()}
    return L


def body_side(ax, x0, y0, h, fill=BODY, forward_head=0.0, sway=0.0, label=None):
    """侧面人形（面朝左）。forward_head：头前伸程度；sway：腰前凸程度。返回 (关键点, 坐标函数)。"""
    P = lambda fx, fy: (x0 + fx * h, y0 + fy * h)  # noqa: E731
    fh, sw = forward_head, sway
    ax.plot(*zip(P(0.235, 0.585), P(0.222, 0.77)), lw=0.115 * h, solid_capstyle="round", color=fill, zorder=2)
    ax.plot(*zip(P(0.222, 0.77), P(0.232, 0.945)), lw=0.09 * h, solid_capstyle="round", color=fill, zorder=2)
    ax.plot(*zip(P(0.242, 0.955), P(0.138, 0.966)), lw=0.05 * h, solid_capstyle="round", color=fill, zorder=2)
    torso = [P(0.158, 0.222), P(0.118 - 0.012 * sw, 0.33), P(0.108 - 0.028 * sw, 0.47), P(0.15, 0.56),
             P(0.205, 0.61), P(0.325 + 0.032 * sw, 0.565), P(0.29 + 0.014 * sw, 0.46),
             P(0.278 + 0.5 * fh, 0.33), P(0.258 + 0.5 * fh, 0.225)]
    ax.plot(*zip(P(0.205 - fh, 0.19), P(0.212, 0.25)), lw=0.072 * h, solid_capstyle="round", color=fill, zorder=2)
    ax.add_patch(PathPatch(catmull(torso), fc=fill, ec="none", zorder=3))
    ax.add_patch(Ellipse(P(0.19 - fh, 0.098), 0.165 * h, 0.2 * h, fc=fill, ec="none", zorder=4))
    ax.add_patch(Polygon([P(0.108 - fh, 0.09), P(0.135 - fh, 0.078), P(0.135 - fh, 0.105)], closed=True,
                         fc=fill, ec="none", zorder=4))
    darker = "#D9DDE3"
    ax.plot(*zip(P(0.215, 0.285), P(0.185, 0.45)), lw=0.075 * h, solid_capstyle="round", color=darker, zorder=5)
    ax.plot(*zip(P(0.185, 0.45), P(0.16, 0.60)), lw=0.06 * h, solid_capstyle="round", color=darker, zorder=5)
    ax.add_patch(Ellipse(P(0.155, 0.645), 0.052 * h, 0.08 * h, angle=6, fc=darker, ec="none", zorder=5))
    L = {k: P(*v) for k, v in {
        "head": (0.19 - fh, 0.098), "brow": (0.115 - fh, 0.085), "ear": (0.19 - fh, 0.105),
        "occiput": (0.258 - fh, 0.11), "vertex": (0.19 - fh, 0.0), "hyoid": (0.172 - fh, 0.19),
        "neckFront": (0.168 - fh, 0.215), "neckBack": (0.245 + 0.5 * fh, 0.215),
        "sternum": (0.128, 0.30), "xiphoid": (0.122, 0.385), "chest": (0.132, 0.34), "ribs": (0.185, 0.36),
        "umbilicus": (0.11 - 0.028 * sw, 0.47), "belly": (0.118 - 0.028 * sw, 0.46),
        "asis": (0.15, 0.555), "pubis": (0.165, 0.60), "iliac": (0.20, 0.545),
        "sacrum": (0.30, 0.575), "ischium": (0.305, 0.60), "glute": (0.33 + 0.032 * sw, 0.565),
        "lowBack": (0.298 + 0.014 * sw, 0.49), "midBack": (0.288 + 0.5 * fh, 0.375),
        "upBack": (0.284 + 0.5 * fh, 0.30), "sh": (0.215, 0.285), "el": (0.185, 0.45), "wr": (0.16, 0.60),
        "hip": (0.235, 0.585), "knee": (0.222, 0.77), "kneeBack": (0.255, 0.77), "ankle": (0.232, 0.945),
        "heel": (0.252, 0.962), "toe": (0.138, 0.966), "arch": (0.196, 0.958),
        "latKnee": (0.222, 0.78), "latAnkle": (0.247, 0.94), "medKnee": (0.212, 0.775), "medShin": (0.218, 0.86),
    }.items()}
    if label:
        T(ax, x0 + 0.21 * h, y0 + h + 14, label, size=13, weight="bold", color=INK, ha="center")
    return L, P
