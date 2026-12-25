#!/usr/bin/env python3
"""生成《特邀番外篇 景顺长城沪港深红利成长低波 A vs 华泰红利低波 ETF》宽屏封面。

设计规范：
- 宽屏比例 2.18:1 (12 x 5.5 英寸, 导出高清 3000 x 1375)
- 深邃买方金融科技深蓝背景 (#0B1120)
- 只体现核心观点与核心数据反差，杜绝多余小字与视觉杂质
- 现代克制、字体重心居中对齐、左右留白严格对称 (<2px)
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.patches as patches
from PIL import Image
import numpy as np

OUTPUT_DIR = Path("indices/红利策略/03_红利ETF五周年实盘大决战/charts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_PATH = OUTPUT_DIR / "特邀_007751_特稿宽屏封面.png"

candidates = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "Noto Sans CJK SC", "SimHei"]
available = {font.name for font in fm.fontManager.ttflist}
family = next((name for name in candidates if name in available), "sans-serif")

fig = plt.figure(figsize=(12, 5.5), dpi=250, facecolor="#0B1120")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_facecolor("#0B1120")
ax.axis("off")

# 1. 顶部装饰线与胶囊标签
ax.plot([0.05, 0.95], [0.965, 0.965], color="#3B82F6", alpha=0.4, linewidth=1.2)
ax.plot([0.35, 0.65], [0.965, 0.965], color="#60A5FA", alpha=0.9, linewidth=2.0)

tag_box = patches.FancyBboxPatch(
    (0.31, 0.88), 0.38, 0.058,
    boxstyle="round,pad=0.008,rounding_size=0.025",
    facecolor="#1E293B", edgecolor="#334155", linewidth=1.0, alpha=0.9
)
ax.add_patch(tag_box)
ax.text(
    0.50, 0.909,
    "红利 ETF 5周年实盘大决战 · 收官番外篇",
    color="#93C5FD", fontsize=11, weight="semibold", fontfamily=family,
    ha="center", va="center"
)

# 2. 主标题与副标题
ax.text(
    0.50, 0.775,
    "传说中的“场外神基”越级踢馆：真能降维打击红利低波？",
    color="#F8FAFC", fontsize=18.5, weight="heavy", fontfamily=family,
    ha="center", va="center"
)

ax.text(
    0.50, 0.675,
    "同台 7.3 年实盘账单：指数几乎打平，实盘少赚 38.0 个百分点！",
    color="#F59E0B", fontsize=13.0, weight="bold", fontfamily=family,
    ha="center", va="center"
)

# 3. 三联核心数据卡片
card_w = 0.26
card_h = 0.28
card_y = 0.31

cards_data = [
    {
        "x": 0.08,
        "title": "同台7.3年累计回报",
        "bench_val": "+118.56%",
        "duel_val": "+80.58%",
        "diff_text": "落后基准 -38.0 pp",
        "diff_sub": "2020年与跟踪摩擦拉差距",
        "tag_color": "#EF4444",
        "bg_color": "#131D31",
        "border_color": "#1E2E4A"
    },
    {
        "x": 0.37,
        "title": "年化复合回报 (CAGR)",
        "bench_val": "+11.31%",
        "duel_val": "+8.44%",
        "diff_text": "每年少赚 -2.9 pp",
        "diff_sub": "两条全收益指数仅差 0.34 pp",
        "tag_color": "#F59E0B",
        "bg_color": "#131D31",
        "border_color": "#1E2E4A"
    },
    {
        "x": 0.66,
        "title": "全周期最大回撤",
        "bench_val": "-16.52%",
        "duel_val": "-19.63%",
        "diff_text": "回撤深了 -3.1 pp",
        "diff_sub": "但年化波动率低了 2.22 pp",
        "tag_color": "#10B981",
        "bg_color": "#131D31",
        "border_color": "#1E2E4A"
    }
]

for c in cards_data:
    box = patches.FancyBboxPatch(
        (c["x"], card_y), card_w, card_h,
        boxstyle="round,pad=0.012,rounding_size=0.03",
        facecolor=c["bg_color"], edgecolor=c["border_color"], linewidth=1.2
    )
    ax.add_patch(box)

    cx = c["x"] + card_w / 2.0

    ax.text(cx, card_y + card_h - 0.045, c["title"], color="#94A3B8", fontsize=10.5, weight="medium", fontfamily=family, ha="center", va="center")

    ax.text(cx - 0.068, card_y + card_h - 0.11, "华泰 50", color="#64748B", fontsize=8.5, fontfamily=family, ha="center", va="center")
    ax.text(cx - 0.068, card_y + card_h - 0.155, c["bench_val"], color="#E2E8F0", fontsize=11.5, weight="bold", fontfamily=family, ha="center", va="center")

    ax.text(cx, card_y + card_h - 0.135, "vs", color="#475569", fontsize=9.5, fontfamily=family, ha="center", va="center")

    ax.text(cx + 0.068, card_y + card_h - 0.11, "景顺沪港深", color="#64748B", fontsize=8.5, fontfamily=family, ha="center", va="center")
    ax.text(cx + 0.068, card_y + card_h - 0.155, c["duel_val"], color="#38BDF8", fontsize=11.5, weight="bold", fontfamily=family, ha="center", va="center")

    pill_w = card_w - 0.035
    pill_h = 0.068
    pill_x = c["x"] + 0.0175
    pill_y = card_y + 0.025
    pill = patches.FancyBboxPatch(
        (pill_x, pill_y), pill_w, pill_h,
        boxstyle="round,pad=0.005,rounding_size=0.02",
        facecolor="#1E293B", edgecolor=c["tag_color"], linewidth=1.0, alpha=0.95
    )
    ax.add_patch(pill)
    ax.text(cx, pill_y + pill_h * 0.62, c["diff_text"], color=c["tag_color"], fontsize=10.5, weight="heavy", fontfamily=family, ha="center", va="center")
    ax.text(cx, pill_y + pill_h * 0.24, c["diff_sub"], color="#94A3B8", fontsize=7.5, fontfamily=family, ha="center", va="center")

# 4. 底部终局结论条
summary_box = patches.FancyBboxPatch(
    (0.08, 0.11), 0.84, 0.11,
    boxstyle="round,pad=0.01,rounding_size=0.025",
    facecolor="#0F172A", edgecolor="#334155", linewidth=1.1
)
ax.add_patch(summary_box)

ax.text(
    0.50, 0.185,
    "【收官结论】 景顺沪港深成长低波 A 定分 78.5 分（精锐/优良段位 · 暂列天梯榜第 6 名）",
    color="#E2E8F0", fontsize=11, weight="bold", fontfamily=family,
    ha="center", va="center"
)

ax.text(
    0.50, 0.138,
    "近5年回撤浅且季季分红，但受港股税耗、5%现金留存与场外费率拖累，未能击败华泰 50",
    color="#94A3B8", fontsize=9.5, fontfamily=family,
    ha="center", va="center"
)

plt.savefig(OUTPUT_PATH, dpi=250, bbox_inches="tight", pad_inches=0.02)
plt.close(fig)

im = Image.open(OUTPUT_PATH)
arr = np.array(im)
bg = np.array([11, 17, 32])
diff = np.abs(arr[:, :, :3] - bg).sum(axis=2)
mask = diff > 20
cols = np.where(mask.any(axis=0))[0]
left_margin = cols[0]
right_margin = arr.shape[1] - 1 - cols[-1]
diff_margin = abs(left_margin - right_margin)
print(f"Size: {arr.shape[1]}x{arr.shape[0]}, Left margin: {left_margin}, Right margin: {right_margin}, Diff: {diff_margin}px")
print(f"收官番外篇封面生成成功: {OUTPUT_PATH}")
