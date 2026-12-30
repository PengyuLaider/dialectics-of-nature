# -*- coding: utf-8 -*-
"""Generate 6 crisp academic concept diagrams in assets/ for dialectics-of-nature (2025 edition).
Uses Pillow with bundled Windows Noto Sans SC / Microsoft YaHei fallback (2x supersampling for razor-sharp rendering).
"""
from __future__ import annotations

import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = SKILL_ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Clean academic light-canvas palette matching high-contrast print & GitHub light/dark viewing
BG = (250, 252, 253)
NAVY = (16, 44, 62)
TEAL = (20, 108, 122)
TEAL_LIGHT = (232, 245, 247)
BLUE = (33, 84, 138)
BLUE_LIGHT = (235, 242, 250)
GREEN = (32, 118, 86)
GREEN_LIGHT = (232, 246, 239)
AMBER = (176, 108, 28)
AMBER_LIGHT = (253, 245, 232)
SLATE = (74, 92, 106)
SLATE_LIGHT = (240, 244, 247)
CRIMSON = (158, 48, 56)
CRIMSON_LIGHT = (252, 239, 240)
BORDER = (196, 210, 220)
TEXT = (24, 36, 46)
MUTED = (92, 108, 120)
WHITE = (255, 255, 255)


def pick_font(bold: bool = False):
    windir = Path(os.environ.get("WINDIR", "")) / "Fonts" if os.environ.get("WINDIR") else Path("/usr/share/fonts")
    names_bold = ["Noto Sans SC Bold (TrueType).otf", "NotoSansCJK-Bold.ttc", "msyhbd.ttc", "simhei.ttf"]
    names_reg = ["Noto Sans SC (TrueType).otf", "NotoSansCJK-Regular.ttc", "msyh.ttc", "simsun.ttc"]
    for name in (names_bold if bold else names_reg):
        p = windir / name
        if p.exists():
            return str(p)
    return None


FONT_B = pick_font(True)
FONT_R = pick_font(False)


def F(size: int, bold: bool = False):
    path = FONT_B if bold else FONT_R
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


class Canvas:
    """2x supersampled drawing helper."""
    def __init__(self, w: int, h: int, title: str, subtitle: str):
        self.w, self.h, self.s = w, h, 2
        self.im = Image.new("RGB", (w * self.s, h * self.s), BG)
        self.d = ImageDraw.Draw(self.im)
        # Top accent stripe
        self.d.rectangle([0, 0, w * self.s, 8 * self.s], fill=NAVY)
        self.d.rectangle([0, 8 * self.s, int(w * 0.36) * self.s, 12 * self.s], fill=TEAL)
        # Header
        self.text((48, 28), title, 28, NAVY, bold=True)
        self.text((48, 66), subtitle, 15, MUTED, bold=False)
        self.line((48, 96), (w - 48, 96), BORDER, width=1.5)

    def _sc(self, x):
        return int(round(x * self.s))

    def text(self, xy, txt, size, color=TEXT, bold=False, anchor="la"):
        self.d.text((self._sc(xy[0]), self._sc(xy[1])), txt, fill=color, font=F(self._sc(size), bold), anchor=anchor)

    def wrap_text(self, xy, txt, max_w, size, color=TEXT, bold=False, line_gap=6):
        font = F(self._sc(size), bold)
        max_px = self._sc(max_w)
        lines, cur = [], ""
        for ch in txt:
            if ch == "\n":
                lines.append(cur)
                cur = ""
                continue
            cand = cur + ch
            bb = self.d.textbbox((0, 0), cand, font=font)
            if bb[2] - bb[0] > max_px and cur:
                lines.append(cur)
                cur = ch
            else:
                cur = cand
        if cur:
            lines.append(cur)
        y = xy[1]
        for ln in lines:
            self.d.text((self._sc(xy[0]), self._sc(y)), ln, fill=color, font=font, anchor="la")
            y += size + line_gap
        return y

    def line(self, p1, p2, color=SLATE, width=2):
        self.d.line([self._sc(p1[0]), self._sc(p1[1]), self._sc(p2[0]), self._sc(p2[1])], fill=color, width=max(1, self._sc(width)))

    def arrow(self, p1, p2, color=TEAL, width=2.5, head=11):
        self.line(p1, p2, color, width)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        a1 = ang + math.pi * 0.84
        a2 = ang - math.pi * 0.84
        pts = [
            (self._sc(p2[0]), self._sc(p2[1])),
            (self._sc(p2[0] + head * math.cos(a1)), self._sc(p2[1] + head * math.sin(a1))),
            (self._sc(p2[0] + head * math.cos(a2)), self._sc(p2[1] + head * math.sin(a2))),
        ]
        self.d.polygon(pts, fill=color)

    def bi_arrow(self, p1, p2, color=TEAL, width=2.2, head=9):
        self.arrow(p1, p2, color, width, head)
        self.arrow(p2, p1, color, width, head)

    def card(self, box, fill=WHITE, border=BORDER, radius=12, header_fill=None, header_h=38, header_text="", header_color=WHITE, header_size=16, lw=1.8):
        x1, y1, x2, y2 = [self._sc(v) for v in box]
        r = self._sc(radius)
        # Subtle shadow
        self.d.rounded_rectangle([x1 + 3, y1 + 4, x2 + 3, y2 + 4], radius=r, fill=(228, 235, 240))
        self.d.rounded_rectangle([x1, y1, x2, y2], radius=r, fill=fill, outline=border, width=max(1, self._sc(lw)))
        if header_fill and header_text:
            hh = self._sc(header_h)
            self.d.rounded_rectangle([x1, y1, x2, y1 + hh], radius=r, fill=header_fill)
            self.d.rectangle([x1, y1 + hh - r, x2, y1 + hh], fill=header_fill)
            self.text(((box[0] + box[2]) / 2, box[1] + header_h / 2), header_text, header_size, header_color, bold=True, anchor="mm")

    def pill(self, cx, cy, w, h, txt, fill=TEAL, color=WHITE, size=14, border=None):
        x1, y1, x2, y2 = [self._sc(v) for v in (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)]
        self.d.rounded_rectangle([x1, y1, x2, y2], radius=self._sc(h / 2), fill=fill, outline=border, width=self._sc(1.5) if border else 0)
        self.text((cx, cy), txt, size, color, bold=True, anchor="mm")

    def footer(self, note: str):
        self.line((48, self.h - 42), (self.w - 48, self.h - 42), BORDER, width=1)
        self.text((48, self.h - 24), note, 12.5, MUTED, anchor="lm")
        self.text((self.w - 48, self.h - 24), "《自然辩证法概论（2025年版）》知识图解", 12.5, MUTED, anchor="rm")

    def save(self, path: Path):
        out = self.im.resize((self.w, self.h), Image.Resampling.LANCZOS)
        out.save(str(path), format="PNG", optimize=True)


def fig01_nature_evolution():
    c = Canvas(1400, 820, "图 1　马克思主义自然观历史演进与三大当代形态辩证关系",
               "依据《自然辩证法概论（2025年版）》第一章（pp.11–56）：否定之否定演进 + 方法论/认识论/方向引领协同")

    # Top row: Historical formation (3 stages)
    c.text((48, 114), "一、历史形成（否定之否定演进，pp.12–37）", 17, NAVY, bold=True)
    stages = [
        ("朴素唯物主义自然观", "古代自然哲学 · pp.12–23", SLATE, SLATE_LIGHT,
         ["• 本原：水火/五行/元气/原子，永恒变化",
          "• 特征：整体直观性、思辨臆测性、自发不彻底",
          "• 中西差异：中重直觉顿悟 vs 希重归纳演绎",
          "• 评价：把握总画面，但缺乏细节科学说明"]),
        ("机械唯物主义自然观", "16–18世纪经典力学 · pp.23–29", BLUE, BLUE_LIGHT,
         ["• 观点：微粒不可分、绝对时空、外力因果",
          "• 特征：机械性、不彻底性（第一推动）、形而上学",
          "• 评价：方法高于古希腊，自然观低于古希腊",
          "• 突破口：康德“星云假说”等打开突破口"]),
        ("辩证唯物主义自然观", "19世纪八大科学成果 · pp.29–37", NAVY, TEAL_LIGHT,
         ["• 特征：实践性、历史性、辩证性、批判性",
          "• 统一：唯物/辩证、自然史/人类史、天然/人工",
          "• 科学基础：从“搜集材料”转入“整理材料”",
          "• 发展：列宁客观实在物质观 + 现代物理证实"]),
    ]
    bw = 390
    xs = [48, 505, 962]
    for (title, sub, hdr, bg, bullets), x in zip(stages, xs):
        c.card((x, 146, x + bw, 356), fill=bg, border=hdr, header_fill=hdr, header_h=44, header_text=title, header_size=17)
        c.text((x + 16, 200), sub, 13, hdr, bold=True)
        y = 228
        for b in bullets:
            y = c.wrap_text((x + 16, y), b, bw - 30, 14, TEXT, line_gap=5) + 3

    c.arrow((438, 250), (503, 250), SLATE, 3)
    c.arrow((895, 250), (960, 250), NAVY, 3)
    # Downward jump arrow to contemporary forms (zero overlap with section heading)
    c.text((48, 372), "二、当代发展形态及其内在辩证统一（pp.37–56）", 17, NAVY, bold=True)
    c.line((1157, 356), (1157, 412), TEAL, 2.5)
    c.line((243, 412), (1157, 412), TEAL, 2.5)
    for tx in (243, 700, 1157):
        c.arrow((tx, 412), (tx, 444), TEAL, 2.5)

    # Bottom row: Three contemporary forms
    contemp = [
        ("系统自然观", "方法论基础 · pp.38–42", TEAL, TEAL_LIGHT,
         ["• 特征：系统性、复杂性、演化性、广义性",
          "• 演化：分叉与突现；开放/远离平衡/非线性/涨落",
          "• 基础：老三论 + 耗散/协同/突变/超循环 + 分形混沌",
          "• 实践：山水林田湖草沙一体化保护与系统治理"]),
        ("人工自然观", "认识论前提 · pp.42–47", AMBER, AMBER_LIGHT,
         ["• 关系：人工自然界 ⊂ 人化自然界（源于天然自然界）",
          "• 特征：主体性、能动性、价值性",
          "• 机制：自复制、自催化、自反馈螺旋演化",
          "• 目标：“人机物”三元融合 → 创建生态型人工自然界"]),
        ("生态自然观（引领）", "指明方向和目标 · pp.47–55", GREEN, GREEN_LIGHT,
         ["• 最新形态：习近平生态文明思想（十个坚持/两山论）",
          "• 特征：全球性、批判性、和谐性",
          "• 机制：能耗双控→碳排放双控；降碳减污扩绿增长",
          "• 蓝图：五大生态文明体系；2035基本实现美丽中国"]),
    ]
    for (title, role, hdr, bg, bullets), x in zip(contemp, xs):
        c.card((x, 446, x + bw, 686), fill=bg, border=hdr, header_fill=hdr, header_h=44, header_text=title, header_size=17)
        c.pill(x + bw / 2, 514, 240, 28, role, fill=WHITE, color=hdr, size=13.5, border=hdr)
        y = 540
        for b in bullets:
            y = c.wrap_text((x + 16, y), b, bw - 30, 13.8, TEXT, line_gap=5) + 3

    # Bottom synthesis ribbon
    c.card((48, 706, 1352, 764), fill=NAVY, border=NAVY, radius=10)
    c.text((700, 735), "核心辩证关系（p.55）：系统自然观提供【方法论基础】  ·  人工自然观提供【认识论前提】  ·  生态自然观指明【发展方向与目标】并引领前两者",
           15.5, WHITE, bold=True, anchor="mm")

    c.footer("依据：2025年版第一章第11–56页　｜　关联路径：R01 自然观演进与生态文明建设贯通线")
    c.save(ASSETS_DIR / "fig01-nature-evolution.png")


def fig02_scitech_structure():
    c = Canvas(1400, 800, "图 2　现代科学技术体系结构、发展动力与成果“三级跳”",
               "依据《自然辩证法概论（2025年版）》第二章（pp.57–84）：一般生产力→直接生产力转化与双动力模型")

    # Left: Science vs Technology立体结构
    c.card((48, 118, 668, 456), fill=BLUE_LIGHT, border=BLUE, header_fill=BLUE, header_h=44, header_text="现代科学体系结构（知识形态的一般生产力）", header_size=17)
    c.card((70, 180, 344, 434), fill=WHITE, border=BLUE, radius=10)
    c.text((207, 204), "学科结构（立体架构）", 15.5, BLUE, bold=True, anchor="mm")
    for idx, (label, desc) in enumerate([
        ("基础科学", "认识世界 · 探索未知规律"),
        ("技术科学", "中间转化桥梁（钱学森）"),
        ("工程科学", "面向工程体系的系统规律"),
    ]):
        yy = 232 + idx * 62
        c.card((88, yy, 326, yy + 50), fill=BLUE_LIGHT, border=BLUE, radius=8, lw=1.2)
        c.text((207, yy + 16), label, 14.5, NAVY, bold=True, anchor="mm")
        c.text((207, yy + 36), desc, 12.5, MUTED, anchor="mm")

    c.card((366, 180, 646, 434), fill=WHITE, border=BLUE, radius=10)
    c.text((506, 204), "知识结构（渗透各学科）", 15.5, BLUE, bold=True, anchor="mm")
    for idx, item in enumerate(["① 科学事实（经验起点）", "② 科学概念（抽象单元）", "③ 科学定律（必然联系）", "④ 科学假说（试探桥梁）", "⑤ 科学理论（逻辑体系）"]):
        yy = 228 + idx * 38
        c.pill(506, yy + 14, 246, 30, item, fill=BLUE_LIGHT if idx < 4 else BLUE, color=NAVY if idx < 4 else WHITE, size=13.5)

    # Right: Technology structure
    c.card((732, 118, 1352, 456), fill=TEAL_LIGHT, border=TEAL, header_fill=TEAL, header_h=44, header_text="现代技术体系结构（人的本质力量 · 直接生产力）", header_size=17)
    c.card((754, 180, 1028, 434), fill=WHITE, border=TEAL, radius=10)
    c.text((891, 204), "门类结构（立体架构）", 15.5, TEAL, bold=True, anchor="mm")
    for idx, (label, desc) in enumerate([
        ("实验技术", "科学探索与测量手段"),
        ("基本技术", "通用基础工艺与工具"),
        ("产业技术", "规模生产与现代工程"),
    ]):
        yy = 232 + idx * 62
        c.card((772, yy, 1010, yy + 50), fill=TEAL_LIGHT, border=TEAL, radius=8, lw=1.2)
        c.text((891, yy + 16), label, 14.5, NAVY, bold=True, anchor="mm")
        c.text((891, yy + 36), desc, 12.5, MUTED, anchor="mm")

    c.card((1050, 180, 1330, 434), fill=WHITE, border=TEAL, radius=10)
    c.text((1190, 204), "形态结构与五对统一", 15.5, TEAL, bold=True, anchor="mm")
    for idx, item in enumerate(["经验形态技术（技能技巧）", "实体形态技术（工具机器）", "知识形态技术（理论工艺）"]):
        yy = 232 + idx * 42
        c.pill(1190, yy + 14, 248, 32, item, fill=TEAL_LIGHT, color=NAVY, size=13.5, border=TEAL)
    c.wrap_text((1066, 366), "五对统一：自然/社会、物质/精神、中立/价值、主体/客体、跃迁/累积（p.71）", 248, 12.8, TEAL, bold=True, line_gap=4)

    # Bi-arrow between Science and Tech
    c.bi_arrow((672, 286), (728, 286), NAVY, 3, 10)
    c.text((700, 260), "科技一体", 12.5, NAVY, bold=True, anchor="mm")

    # Middle band: Three leaps (三级跳)
    c.card((48, 478, 1352, 578), fill=WHITE, border=NAVY, radius=12, lw=2)
    c.text((70, 502), "科技成果转化“三级跳”（p.74）", 15.5, NAVY, bold=True)
    leaps = [("第一跳：科学研究", "基础研究三导向：战略/前沿/市场", BLUE),
             ("第二跳：实验开发", "中试熟化 · 破解技术手段瓶颈", TEAL),
             ("第三跳：推广应用", "对接国家/人民/市场需求 → 新质生产力", GREEN)]
    for idx, (t1, t2, col) in enumerate(leaps):
        lx = 340 + idx * 336
        c.card((lx, 492, lx + 296, 564), fill=col, border=col, radius=10)
        c.text((lx + 148, 516), t1, 16, WHITE, bold=True, anchor="mm")
        c.text((lx + 148, 544), t2, 12.5, (235, 246, 248), anchor="mm")
        if idx < 2:
            c.arrow((lx + 298, 528), (lx + 334, 528), NAVY, 3)

    # Bottom row: Science laws vs Tech 3 driving forces
    c.card((48, 600, 682, 742), fill=SLATE_LIGHT, border=SLATE, radius=12)
    c.text((70, 616), "科学发展三大规律（pp.79–80）", 16, NAVY, bold=True)
    c.wrap_text((70, 646), "• 纵向：渐进（科学进化）与飞跃（科学革命）辩证统一\n• 横向：高度分化与高度综合统一（边缘/交叉学科涌现）\n• 总体：继承（量变积累）与创新（质变目的）辩证统一", 590, 14, TEXT, line_gap=7)

    c.card((718, 600, 1352, 742), fill=AMBER_LIGHT, border=AMBER, radius=12)
    c.text((740, 616), "技术发展三大动力（克服自主论与社会建构论极端，pp.81–84）", 16, AMBER, bold=True)
    c.wrap_text((740, 646), "• 基本动力：社会需求与技术发展水平之间的矛盾\n• 直接动力：技术目的与技术手段之间的矛盾\n• 重要推动力：科学技术交叉融合（基础研究源头 + 工程科技发动机）", 590, 14, TEXT, line_gap=7)

    c.footer("依据：2025年版第二章第57–84页　｜　严防混淆：一般生产力 vs 直接生产力；基本动力 vs 直接动力")
    c.save(ASSETS_DIR / "fig02-scitech-structure.png")


def fig03_methodology_matrix():
    c = Canvas(1400, 820, "图 3　马克思主义科学技术方法论四维协同矩阵",
               "依据《自然辩证法概论（2025年版）》第三章（pp.85–118）：以辩证思维与系统思维为核心，贯通科研与工程全流程")

    quads = [
        ((48, 116, 682, 390), NAVY, BLUE_LIGHT, "第一维：辩证思维方法（第一节 · pp.87–94）",
         ["1. 问题意识与问题导向：理论创新从问题开始，瞄准卡点痛点",
          "2. 分析与综合：分析是研究，综合是创造，相互渗透转化",
          "3. 归纳与演绎：归纳或然（存归纳问题）+ 演绎必然，互补转化",
          "4. 从抽象到具体：感性具体 → 思维抽象 → 理性具体（两次飞跃）",
          "5. 历史与逻辑统一：与客观历史进程和思维历史进程双重统一"]),
        ((718, 116, 1352, 390), TEAL, TEAL_LIGHT, "第二维：创新思维方法（第二节 · pp.95–102）",
         ["1. 收敛与发散张力：只发散劳而无功，只收敛难有创造",
          "2. 逻辑与非逻辑统一：类比推理（或然桥梁）+ 想象灵感开拓思路",
          "3. 直觉与顿悟特征：直接迅捷或然 / 突发诱发豁然开朗（重积累）",
          "4. 批判性思维：提探索性问题，实践逻辑检验，与创造思维互补",
          "5. 移植/交叉/跨学科：回应“极宏观/极微观/极端条件/极综合交叉”"]),
        ((48, 486, 682, 760), GREEN, GREEN_LIGHT, "第三维：数学、系统、复杂性与战略思维（第三节 · pp.102–111）",
         ["1. 数学方法：数学方程、数学建模、数学统计、数学实验（精准思维）",
          "2. 系统方法：系统分析/综合、硬系统（确定工程）vs 软系统（人类活动）",
          "   反馈控制方法 + 信息方法（不割断联系考察结构功能演化）",
          "3. 复杂性方法六特性：自组织、多样、融贯、整体、协同、相关（大数据）",
          "4. 战略性思维【2025新版】：战略与战术统一，顶层设计操其要/分其详"]),
        ((718, 486, 1352, 760), AMBER, AMBER_LIGHT, "第四维：科学实践与技术活动方法（第四节 · pp.111–118）",
         ["1. 科学实践：科学观察（不干预）与科学实验（纯化/强化/可重复）",
          "2. 观察实验与理论：双向互动，吸收“实验独立生命”，实验更具基础地位",
          "3. 科学仪器与实验室：倍增器/指示剂/先行官；建构微观人工世界并操控",
          "4. 技术思维五特点：可行性、价值性、限制性、“顶天立地”两极、系统性",
          "5. 技术活动五法：技术构思、技术发明(TRIZ)、技术试验、预测、评估"]),
    ]

    for box, hdr, bg, title, lines in quads:
        c.card(box, fill=bg, border=hdr, header_fill=hdr, header_h=42, header_text=title, header_size=15.5)
        y = box[1] + 54
        for ln in lines:
            y = c.wrap_text((box[0] + 18, y), ln, (box[2] - box[0]) - 34, 14, TEXT, line_gap=5) + 4

    # Dedicated clean middle core banner (zero overlap with cards)
    c.card((240, 408, 1160, 468), fill=NAVY, border=NAVY, radius=12)
    c.text((700, 438), "方法论核心：辩证思维与系统思维　｜　六大要素互促统一　｜　指导具体科研 · 绝不代替具体研究",
           15.5, WHITE, bold=True, anchor="mm")

    c.footer("依据：2025年版第三章第85–118页　｜　2025版重点新增：战略性思维与顶层设计、“四个极”前沿趋势")
    c.save(ASSETS_DIR / "fig03-methodology-matrix.png")


def fig04_sts_governance():
    c = Canvas(1400, 820, "图 4　科学技术社会运行、风险治理与科学民主决策闭环",
               "依据《自然辩证法概论（2025年版）》第四章（pp.119–151）：打破“科学例外论”，构建多元共治格局")

    # Top strip: Social Support + Social Function
    c.card((48, 118, 678, 250), fill=BLUE_LIGHT, border=BLUE, header_fill=BLUE, header_h=38, header_text="社会支撑与建制（第二节 · pp.128–138）", header_size=15.5)
    c.wrap_text((66, 170), "• 五大支撑：政治 · 经济（需求/基础/竞争）· 文化（李约瑟难题）· 教育 · 哲学\n• 组织演进：国家计划指导 · 企业主导产学研三螺旋 · 有机连带 · e-科学/DeepSeek 协作", 594, 13.8, TEXT, line_gap=10)

    c.card((722, 118, 1352, 250), fill=CRIMSON_LIGHT, border=CRIMSON, header_fill=CRIMSON, header_h=38, header_text="异化警示与科技风险特征（第一/三节 · pp.126,150）", header_size=15.5)
    c.wrap_text((740, 168), "• 异化归因：根源在资本主义生产关系与资本逻辑（非科技本身；评析法兰克福学派局限）\n• 科技风险四特征：不确定性 · 增殖性 · 潜在性 · 不可逆性 → 绝不能“科学能做的就去做”", 594, 13.8, TEXT, line_gap=7)

    # Middle: Critique of Scientific Exceptionalism (4 boxes crossed / refuted)
    c.card((48, 274, 1352, 434), fill=WHITE, border=CRIMSON, radius=12, lw=1.8)
    c.text((70, 290), "破除“科学例外论”四重迷思（p.148–149）", 16.5, CRIMSON, bold=True)
    excs = [
        ("知识论例外论（错）", "风险横跨环境健康伦理，\n专家认知有限且可能出错"),
        ("柏拉图式例外论（错）", "科技深奥不能排斥公众，\n忽视直接承担者外行优势"),
        ("社会学例外论（错）", "专家并非绝对价值中立，\n可能与资本/权力形成共谋"),
        ("经济学例外论（错）", "无确证表明科技收益\n必然大于不可逆风险成本"),
    ]
    for i, (h, d) in enumerate(excs):
        ex = 68 + i * 320
        c.card((ex, 326, ex + 300, 418), fill=CRIMSON_LIGHT, border=CRIMSON, radius=8, lw=1.2)
        c.text((ex + 150, 348), h, 14.5, CRIMSON, bold=True, anchor="mm")
        c.wrap_text((ex + 16, 368), d, 270, 13, TEXT, line_gap=4)

    # Down arrows into Tripartite Democratic Governance
    for ax in (250, 700, 1150):
        c.arrow((ax, 436), (ax, 476), TEAL, 2.8)

    # Bottom: Tripartite Governance (Experts / Public / Government)
    tri = [
        ("科技专家：诚实代理人", TEAL, TEAL_LIGHT,
         ["• 皮尔克四角色中优先扮演：",
          "  【政策选择的诚实代理人】（p.150）",
          "• 恪守默顿四原则与工程师四大伦理",
          "  （公众安全健康福祉居首位）",
          "• 如实呈现多元方案与风险收益"]),
        ("社会公众：权利人与行动者", GREEN, GREEN_LIGHT,
         ["• 是技术产品使用者与风险直接承担者",
          "• 从现实生活与社会文化视域评估风险",
          "• 发挥外行知识优势与民主监督作用",
          "• 促进科学文化（求真/力度）与人文",
          "  文化（求善求美/温度）良性互动"]),
        ("政府部门：科学民主决策主体", NAVY, BLUE_LIGHT,
         ["• 建立科技咨询支撑与高水平科技智库",
          "• 杜绝“领导拍脑袋、专家看眼色”",
          "• 坚持公共性、正当性、可归责性",
          "• 推动环境技术创新与生态体制改革",
          "• 健全科技伦理审查与生成式AI立法"]),
    ]
    for i, (hdr, col, bg, bullets) in enumerate(tri):
        tx = 48 + i * 442
        c.card((tx, 480, tx + 416, 702), fill=bg, border=col, header_fill=col, header_h=42, header_text=hdr, header_size=16)
        y = 536
        for b in bullets:
            c.text((tx + 18, y), b, 13.8, TEXT)
            y += 28

    c.bi_arrow((466, 590), (488, 590), NAVY, 2.4, 8)
    c.bi_arrow((908, 590), (930, 590), NAVY, 2.4, 8)

    # Bottom governance ribbon
    c.card((48, 718, 1352, 766), fill=NAVY, border=NAVY, radius=10)
    c.text((700, 742), "治理红线：反对科技万能论（科学主义）但严防滑向激进“反科学”（p.143）  ·  统筹国计民生、环境保护与科技向善",
           15, WHITE, bold=True, anchor="mm")

    c.footer("依据：2025年版第四章第119–151页　｜　关联路径：R06 科技风险评价、伦理规范与公共决策民主化线")
    c.save(ASSETS_DIR / "fig04-sts-governance.png")


def fig05_china_scitech_timeline():
    c = Canvas(1400, 820, "图 5　中国的马克思主义科学技术观三阶段跃迁与“教育—科技—人才”循环",
               "依据《自然辩证法概论（2025年版）》第五章（pp.152–208）：站起来 → 富起来 → 强起来一脉相承与与时俱进")

    cols = [
        ("第一阶段 · 毛泽东思想", "站起来 · 奠基与自力更生（pp.152–165）", SLATE, SLATE_LIGHT, [
            ("科技创新观", "向科学进军；三项实践；反对“代替论”和“实证论”；四大社会功能"),
            ("科技人才观", "又红又专；1956宣布知识分子绝大部分属工人阶级一部分；与工农结合"),
            ("科技发展观", "“百家争鸣”方针；自力更生为主、有分析批判学习外国；技术革新 vs 技术革命"),
        ]),
        ("第二阶段 · 邓江胡思想理论", "富起来 · 改革开放与自主创新（pp.166–178）", BLUE, BLUE_LIGHT, [
            ("科技创新观", "第一生产力（邓）；科教兴国（江）；科技体制改革；自主创新型国家与创新文化（胡）"),
            ("科技人才观", "尊重知识尊重人才（邓）；人才是关键（江）；“四用机制”与人才强国战略（胡）"),
            ("科技发展观", "经济建设主战场；以人为本民生科技；可持续发展；发展高科技产业化；21世纪三大伦理（江）"),
        ]),
        ("第三阶段 · 习近平新时代思想", "强起来 · 科技自立自强与强国（pp.178–208）", TEAL, TEAL_LIGHT, [
            ("科技创新观", "创新第一动力；高水平科技自立自强；新型举国体制与四大战略科技力量；四链融合；科普两翼；新质生产力"),
            ("科技人才观", "人才第一资源；国家战略人才力量（含卓越工程师/大国工匠）；世界重要人才中心；破除“四唯”"),
            ("科技发展观", "党的全面领导；四个面向；AI头雁与高端智能绿色制造；绿色低碳转型；科技强军；生成式AI向上向善；全球治理"),
        ]),
    ]
    bw = 416
    xs = [48, 492, 936]
    for (title, sub, hdr, bg, rows), x in zip(cols, xs):
        c.card((x, 118, x + bw, 540), fill=bg, border=hdr, header_fill=hdr, header_h=44, header_text=title, header_size=16.5)
        c.text((x + bw / 2, 178), sub, 13, hdr, bold=True, anchor="mm")
        ry = 198
        for rhead, rtxt in rows:
            rh = 104
            c.card((x + 14, ry, x + bw - 14, ry + rh), fill=WHITE, border=BORDER, radius=8, lw=1.2)
            c.text((x + 26, ry + 10), rhead, 14, hdr, bold=True)
            c.wrap_text((x + 26, ry + 32), rtxt, bw - 52, 13, TEXT, line_gap=4)
            ry += rh + 10

    c.arrow((466, 330), (490, 330), NAVY, 3, 9)
    c.arrow((910, 330), (934, 330), TEAL, 3, 9)

    # Bottom Left: Education - S&T - Talent Triangle / Loop
    c.card((48, 566, 712, 760), fill=WHITE, border=NAVY, radius=12, lw=1.8)
    c.text((70, 582), "中国式现代化的基础性、战略性支撑（p.191, 201）", 15.5, NAVY, bold=True)
    c.pill(162, 650, 172, 46, "教育是基础\n（优先发展）", fill=BLUE, color=WHITE, size=13.5)
    c.pill(380, 650, 172, 46, "科技是关键\n（自立自强）", fill=TEAL, color=WHITE, size=13.5)
    c.pill(598, 650, 172, 46, "人才是根本\n（引领驱动）", fill=GREEN, color=WHITE, size=13.5)
    c.bi_arrow((254, 650), (288, 650), NAVY, 2.2, 7)
    c.bi_arrow((472, 650), (506, 650), NAVY, 2.2, 7)
    c.wrap_text((70, 694), "一体推进教育发展、科技创新、人才培养，畅通良性循环 → 2035年建成教育强国、科技强国、人才强国，跻身创新型国家前列。", 620, 13.8, TEXT, line_gap=5)

    # Bottom Right: 6 Basic Features (2025 edition pp.207-208)
    c.card((736, 566, 1352, 760), fill=NAVY, border=NAVY, radius=12)
    c.text((760, 582), "中国的马克思主义科学技术观六大基本特征（pp.207–208）", 15.5, WHITE, bold=True)
    feats = [
        ("时代性", "随主要矛盾演进"),
        ("实践性", "立足国内外实践"),
        ("科学性", "把握规律成体系"),
        ("创新性", "继承创新重创新"),
        ("人本性", "科技造福于人民"),
        ("反思性【2025】", "科技伦理与向善"),
    ]
    for idx, (fn, fd) in enumerate(feats):
        row, col = divmod(idx, 3)
        fx = 758 + col * 194
        fy = 620 + row * 66
        fill = TEAL if idx == 5 else (32, 66, 88)
        c.card((fx, fy, fx + 182, fy + 54), fill=fill, border=(95, 165, 178), radius=8, lw=1.2)
        c.text((fx + 91, fy + 18), fn, 14.5, WHITE, bold=True, anchor="mm")
        c.text((fx + 91, fy + 38), fd, 12, (206, 232, 238), anchor="mm")

    c.footer("依据：2025年版第五章第152–208页　｜　自主创新是安身立命之本，开放合作是强本之基（p.206）")
    c.save(ASSETS_DIR / "fig05-china-scitech-timeline.png")


def fig06_system_overview():
    c = Canvas(1400, 820, "图 6　《自然辩证法概论（2025年版）》全书五大板块与八条跨章路径全景",
               "马克思主义理论研究和建设工程重点教材（第4版）整体逻辑架构与 Skill 离线能力映射")

    # Top bar: Intro
    c.card((48, 114, 1352, 172), fill=NAVY, border=NAVY, radius=10)
    c.text((700, 143), "绪论（pp.1–10）：联结马克思主义与具体科学技术的中间环节 · 综合性 / 交叉性 / 哲理性 · 鲜明意识形态与理论教育功能",
           15.5, WHITE, bold=True, anchor="mm")

    # 5 Pillars in middle
    pillars = [
        ("第一章", "马克思主义\n自然观", "pp.11–56", GREEN, GREEN_LIGHT, "理论基础\n朴素→机械→辩证\n系统/人工/生态\n习近平生态文明思想"),
        ("第二章", "马克思主义\n科学技术观", "pp.57–84", BLUE, BLUE_LIGHT, "本体论与认识论\n一般vs直接生产力\n体系结构与三级跳\n发展模式与三动力"),
        ("第三章", "马克思主义\n科技方法论", "pp.85–118", TEAL, TEAL_LIGHT, "辩证与系统核心\n问题导向与创新\n复杂性与战略思维\n观察实验与技术法"),
        ("第四章", "马克思主义\n科技社会论", "pp.119–151", AMBER, AMBER_LIGHT, "STS运行与治理\n异化与制度归因\n默顿与工程师伦理\n破例外论民主决策"),
        ("第五章", "中国的马克思\n主义科技观", "pp.152–208", CRIMSON, CRIMSON_LIGHT, "中国化最新形态\n毛 / 邓江胡 / 习\n自立自强新质生产力\n六大特征与AI向善"),
    ]
    pw = 248
    for idx, (ch, name, pgs, col, bg, desc) in enumerate(pillars):
        px = 48 + idx * 264
        c.arrow((px + pw / 2, 172), (px + pw / 2, 200), col, 2.2, 8)
        c.card((px, 204, px + pw, 444), fill=bg, border=col, header_fill=col, header_h=68, header_text=" ")
        c.text((px + pw / 2, 224), f"{ch}　{pgs}", 13.5, (218, 238, 245), bold=False, anchor="mm")
        c.text((px + pw / 2, 250), name.replace("\n", ""), 15.5, WHITE, bold=True, anchor="mm")
        c.wrap_text((px + 18, 290), desc, pw - 34, 14, TEXT, line_gap=10)
        c.arrow((px + pw / 2, 444), (px + pw / 2, 474), col, 2.2, 8)

    # Epilogue bar
    c.card((48, 478, 1352, 532), fill=SLATE, border=SLATE, radius=10)
    c.text((700, 505), "结束语（pp.209–210）：开放的理论体系 · 指导但不代替具体科学研究 · 在具体科研与工程实践中走向【自觉的自然辩证法】",
           15, WHITE, bold=True, anchor="mm")

    # Bottom: 8 cross-chapter routes
    c.card((48, 554, 1352, 762), fill=WHITE, border=BORDER, radius=12, lw=1.6)
    c.text((70, 570), "内置 8 条跨章综合逻辑路径（knowledge.py routes）", 16, NAVY, bold=True)
    routes = [
        ("R01", "自然观演进与生态文明贯通线（1→4→5章）"),
        ("R02", "科技本质、异化与人文治理主线（2→4→5章）"),
        ("R03", "科学发展模式与实践方法变革线（2→3章）"),
        ("R04", "系统、复杂性与战略顶层设计线（1→3→5章）"),
        ("R05", "技术本质、动力与工程活动线（2→3→4章）"),
        ("R06", "科技风险评价与民主决策治理线（4→5章）"),
        ("R07", "中国科技观三阶段与自立自强线（0→5→6章）"),
        ("R08", "工科“双碳”/智能网联实践映射线（全书）"),
    ]
    for idx, (rid, rname) in enumerate(routes):
        row, col = divmod(idx, 2)
        rx = 70 + col * 640
        ry = 606 + row * 36
        c.pill(rx + 28, ry + 12, 52, 24, rid, fill=TEAL, color=WHITE, size=12.5)
        c.text((rx + 64, ry + 12), rname, 14, TEXT, anchor="lm")

    c.footer("dialectics-of-nature v1.1.0 · 85知识卡 · 85术语 · 50纠错 · 51精准引文 · 10对比表 · 60题库 · 3套Word模拟卷 · 速查手册导出")
    c.save(ASSETS_DIR / "fig06-system-overview.png")


def main():
    fig01_nature_evolution()
    fig02_scitech_structure()
    fig03_methodology_matrix()
    fig04_sts_governance()
    fig05_china_scitech_timeline()
    fig06_system_overview()
    for p in sorted(ASSETS_DIR.glob("fig*.png")):
        im = Image.open(p)
        print("Generated:", p.name, im.size, p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
