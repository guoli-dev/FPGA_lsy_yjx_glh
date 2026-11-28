# -*- coding: utf-8 -*-
"""
Generate the defence deck for the PH1P35 vision system.

Everything is data-driven: each slide is one entry in build_deck().
Run:  python gen_ppt.py
"""
import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

OUT = r"D:\FPGA决赛\docs\答辩演示_v2.pptx"

W, H = 960, 540                      # points, 16:9
MARGIN = 56                          # left/right margin
BODY_TOP = 132                       # where content starts under the title

NAVY = RGBColor(0x14, 0x2B, 0x4F)
NAVY2 = RGBColor(0x2E, 0x51, 0x87)
RED = RGBColor(0xB3, 0x24, 0x2F)
INK = RGBColor(0x1E, 0x22, 0x28)
GREY = RGBColor(0x5A, 0x63, 0x70)
GREY2 = RGBColor(0x8A, 0x92, 0x9E)
PANEL = RGBColor(0xF4, 0xF5, 0xF8)
HAIR = RGBColor(0xD8, 0xDC, 0xE3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "微软雅黑"
MONO = "Consolas"

_page_jobs = []          # (slide, textbox) pairs, filled at the end


# ---------------------------------------------------------------- low level
def _ea(run, name=FONT):
    """Make sure the East-Asian glyphs use `name` too."""
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", name)
    run.font.name = name


def tb(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def para(tf, s, size=13, bold=False, color=INK, align=PP_ALIGN.LEFT,
         spacing=1.32, before=0, after=0, font=FONT, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = spacing
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    _ea(r, font)
    return p


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    sh.text_frame.word_wrap = True
    sh.text_frame.margin_left = 0
    sh.text_frame.margin_right = 0
    sh.text_frame.margin_top = 0
    sh.text_frame.margin_bottom = 0
    return sh


def slide_new(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


# ---------------------------------------------------------------- blocks
def head(slide, title, page=None):
    """Red tick + title + hairline + page number."""
    rect(slide, MARGIN, 46, 34, 3, fill=RED)
    t = tb(slide, MARGIN, 60, W - 2 * MARGIN - 80, 44)
    para(t, title, size=27, bold=True, color=NAVY, first=True)
    rect(slide, MARGIN, 112, W - 2 * MARGIN, 0.9, fill=HAIR)
    if page is not None:
        p = tb(slide, W - MARGIN - 70, 40, 70, 18)
        para(p, "", size=9.5, color=GREY2, align=PP_ALIGN.RIGHT, first=True)
        _page_jobs.append((slide, p))


def section(prs, num, title, sub):
    s = slide_new(prs)
    rect(s, 0, 0, W, H, fill=NAVY)
    n = tb(s, MARGIN, 150, 300, 90)
    para(n, num, size=64, bold=True, color=RGBColor(0x33, 0x4E, 0x7C), first=True)
    t = tb(s, MARGIN, 238, W - 2 * MARGIN, 70)
    para(t, title, size=34, bold=True, color=WHITE, first=True)
    rect(s, MARGIN, 318, 62, 3, fill=RED)
    sb = tb(s, MARGIN, 336, W - 2 * MARGIN, 30)
    para(sb, sub, size=13, color=RGBColor(0xB9, 0xC4, 0xD6), first=True)
    return s


def bullets(slide, items, x=MARGIN, y=BODY_TOP, w=W - 2 * MARGIN, gap=16):
    """items: list of (heading, body). One block per item."""
    cy = y
    for h, body in items:
        tf = tb(slide, x, cy, w, 20)
        para(tf, h, size=15, bold=True, color=NAVY, first=True)
        cy += 26
        if body:
            tf2 = tb(slide, x, cy, w, 20)
            para(tf2, body, size=12, color=GREY, first=True)
            cy += 20 + (body.count("\n") * 16)
        rect(slide, x, cy, w, 0.8, fill=HAIR)
        cy += gap


def cards(slide, items, y=BODY_TOP, h=150, gap=18, x=MARGIN, w=None,
          head_size=14, body_size=11.5, spacing=1.36, pad=22,
          anchor=MSO_ANCHOR.TOP):
    w = w or (W - 2 * MARGIN)
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, (hd, body) in enumerate(items):
        cx = x + i * (cw + gap)
        rect(slide, cx, y, cw, h, fill=PANEL)
        rect(slide, cx, y, cw, 3, fill=RED if i % 2 == 0 else NAVY2)
        tf = tb(slide, cx + pad, y + 24, cw - 2 * pad, h - 34, anchor=anchor)
        para(tf, hd, size=head_size, bold=True, color=NAVY, first=True, after=8)
        para(tf, body, size=body_size, color=GREY, spacing=spacing)


def kpis(slide, items, y=170):
    """items: (value, unit, label, note)"""
    n = len(items)
    w = W - 2 * MARGIN
    gap = 22
    cw = (w - gap * (n - 1)) / n
    for i, (val, unit, label, note) in enumerate(items):
        x = MARGIN + i * (cw + gap)
        tf = tb(slide, x, y, cw, 18)
        para(tf, label, size=11, color=GREY, first=True)
        rect(slide, x, y + 24, 26, 2, fill=RED)
        tf2 = tb(slide, x, y + 34, cw, 44)
        p = tf2.paragraphs[0]
        p.line_spacing = 1.0
        r = p.add_run()
        r.text = val
        r.font.size = Pt(34)
        r.font.bold = True
        r.font.color.rgb = NAVY
        _ea(r)
        if unit:
            r2 = p.add_run()
            r2.text = " " + unit
            r2.font.size = Pt(12)
            r2.font.color.rgb = GREY
            _ea(r2)
        if note:
            tf3 = tb(slide, x, y + 84, cw, 30)
            para(tf3, note, size=10.5, color=GREY2, first=True)


def table(slide, rows, col_ratio, y=BODY_TOP, h=300, fs=11, head_fs=None,
          x=MARGIN, w=None, align=None, bold_col0=False):
    w = w or (W - 2 * MARGIN)
    nr, nc = len(rows), len(rows[0])
    shape = slide.shapes.add_table(nr, nc, Pt(x), Pt(y), Pt(w), Pt(h))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    total = sum(col_ratio)
    for i, r in enumerate(col_ratio):
        tbl.columns[i].width = Pt(w * r / total)
    rh = h / nr
    for j in range(nr):
        tbl.rows[j].height = Pt(rh)
    head_fs = head_fs or fs
    for j, row in enumerate(rows):
        for i, cell_text in enumerate(row):
            cell = tbl.cell(j, i)
            cell.margin_left = Pt(10)
            cell.margin_right = Pt(8)
            cell.margin_top = Pt(4)
            cell.margin_bottom = Pt(4)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if j == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = WHITE if j % 2 else PANEL
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.18
            if align:
                p.alignment = align[i]
            else:
                p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(cell_text)
            r.font.size = Pt(head_fs if j == 0 else fs)
            r.font.bold = (j == 0) or (bold_col0 and i == 0)
            r.font.color.rgb = WHITE if j == 0 else INK
            _ea(r)
    return tbl


def callout(slide, s, y=452, h=40):
    rect(slide, MARGIN, y, 3, h, fill=RED)
    tf = tb(slide, MARGIN + 16, y + 6, W - 2 * MARGIN - 20, h - 10)
    para(tf, s, size=12.5, color=INK, first=True, spacing=1.3)


def flow_row(slide, items, y, h=58, gap=26, x=MARGIN, w=None, arrow=True,
             arrow_dir="right"):
    w = w or (W - 2 * MARGIN)
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, s in enumerate(items):
        cx = x + i * (cw + gap)
        rect(slide, cx, y, cw, h, fill=WHITE, line=HAIR)
        tf = tb(slide, cx + 6, y + 8, cw - 12, h - 16, anchor=MSO_ANCHOR.MIDDLE)
        for k, line in enumerate(s.split("\n")):
            para(tf, line, size=11.5 if k else 12.5, bold=(k == 0), color=INK,
                 align=PP_ALIGN.CENTER, first=(k == 0), spacing=1.2)
        if arrow and i < n - 1:
            shape = MSO_SHAPE.RIGHT_ARROW if arrow_dir == "right" else MSO_SHAPE.LEFT_ARROW
            ar = slide.shapes.add_shape(shape, Pt(cx + cw + 5),
                                        Pt(y + h / 2 - 4), Pt(gap - 10), Pt(8))
            ar.shadow.inherit = False
            ar.fill.solid()
            ar.fill.fore_color.rgb = GREY2
            ar.line.fill.background()


def code_box(slide, lines, x, y, w, h, fs=10):
    rect(slide, x, y, w, h, fill=RGBColor(0x1E, 0x22, 0x28))
    tf = tb(slide, x + 14, y + 12, w - 28, h - 24)
    for k, line in enumerate(lines):
        para(tf, line, size=fs, color=RGBColor(0xD6, 0xDC, 0xE6), first=(k == 0),
             spacing=1.42, font=MONO)


# ---------------------------------------------------------------- slides
def cover(prs):
    s = slide_new(prs)
    PANEL_W = 648
    rect(s, 0, 0, PANEL_W, H, fill=NAVY)
    k = tb(s, MARGIN, 84, PANEL_W - 2 * MARGIN, 20)
    para(k, "全国大学生嵌入式芯片与系统设计竞赛 · FPGA 创新设计赛道",
         size=10.5, color=RGBColor(0xA8, 0xB6, 0xCC), first=True)
    rect(s, MARGIN, 118, 34, 3, fill=RED)
    t = tb(s, MARGIN, 138, PANEL_W - 2 * MARGIN, 140)
    para(t, "PH1P35 实时视觉感知", size=36, bold=True, color=WHITE, first=True, spacing=1.28)
    para(t, "与智能小车系统", size=36, bold=True, color=WHITE, spacing=1.28)
    sb = tb(s, MARGIN, 306, PANEL_W - 2 * MARGIN - 20, 90)
    para(sb, "MIPI 采集 → ISP 处理 → 三色连通域跟踪", size=12.5,
         color=RGBColor(0xC5, 0xCF, 0xDF), first=True, spacing=1.6)
    para(sb, "→ 720p60 显示 → 底盘闭环", size=12.5,
         color=RGBColor(0xC5, 0xCF, 0xDF), spacing=1.6)
    rect(s, MARGIN, 424, PANEL_W - 2 * MARGIN, 0.8, fill=RGBColor(0x33, 0x4E, 0x7C))
    m = tb(s, MARGIN, 442, PANEL_W - 2 * MARGIN, 40)
    para(m, "安路 PH1P35MDG324-3　|　Tang Dynasty 6.2.168116",
         size=10.5, color=RGBColor(0x8E, 0x9E, 0xB8), first=True)

    # right side: the three numbers that carry the whole talk
    x0 = 700
    for i, (v, lab) in enumerate([("720p60", "采集即显示，不降帧"),
                                  ("96 bit", "每拍 4 像素并行"),
                                  ("89.88 %", "Slice 占用，0 违例")]):
        yy = 150 + i * 96
        rect(s, x0, yy, 34, 2, fill=RED)
        tf = tb(s, x0, yy + 14, 210, 34)
        para(tf, v, size=23, bold=True, color=NAVY, first=True)
        tf2 = tb(s, x0, yy + 50, 210, 22)
        para(tf2, lab, size=10.5, color=GREY, first=True)


def agenda(prs, page):
    s = slide_new(prs)
    head(s, "汇报提纲：六个部分，从架构到算法到验证", page)
    items = [
        ("01", "系统总览", "三层架构、硬件选型、工作量"),
        ("02", "图像流水线", "每拍 4 像素、双时钟、帧缓存"),
        ("03", "核心算法", "四条判据、连通域、AWB"),
        ("04", "底盘控制", "8 字节链路、双环 PID"),
        ("05", "结果与验证", "时序资源、三个真 bug"),
        ("06", "工程结构", "四个目录与代码规模"),
    ]
    for i, (num, t1, t2) in enumerate(items):
        col, row = i % 2, i // 2
        x = MARGIN + col * 428
        y = 150 + row * 108
        rect(s, x, y, 400, 88, fill=PANEL)
        rect(s, x, y, 3, 88, fill=RED if col == 0 else NAVY2)
        tf = tb(s, x + 18, y + 14, 60, 26)
        para(tf, num, size=16, bold=True, color=RED if col == 0 else NAVY2, first=True)
        tf2 = tb(s, x + 18, y + 40, 360, 20)
        para(tf2, t1, size=14, bold=True, color=NAVY, first=True)
        tf3 = tb(s, x + 18, y + 62, 360, 18)
        para(tf3, t2, size=10.5, color=GREY, first=True)


def s_arch(prs, page):
    s = slide_new(prs)
    head(s, "系统架构：三层解耦，接口稳定", page)
    cols = [
        ("感知层", "FPGA", ["MIPI 2-lane 采集", "ISP：去马赛克 → 白平衡 → Gamma",
                          "四路视觉算法并行", "HDMI 720p60 输出"]),
        ("控制层", "CYT4BB7", ["接收 8 字节视觉帧", "颜色决策 + 偏差求向",
                             "麦轮解算 → 四轮 PID", "200 ms 丢链停车"]),
        ("监控层", "上位机", ["UDP 6001 收遥测", "实时显示三色偏差/宽度",
                            "UDP 6002 下发调参", "换场地不必重编"]),
    ]
    w = (W - 2 * MARGIN - 2 * 24) / 3
    for i, (layer, dev, lines) in enumerate(cols):
        x = MARGIN + i * (w + 24)
        rect(s, x, 146, w, 240, fill=PANEL)
        tf = tb(s, x + 18, 164, w - 36, 20)
        para(tf, layer, size=11, color=RED, first=True)
        tf2 = tb(s, x + 18, 184, w - 36, 24)
        para(tf2, dev, size=17, bold=True, color=NAVY, first=True)
        tf3 = tb(s, x + 18, 220, w - 36, 150)
        for k, ln in enumerate(lines):
            para(tf3, "· " + ln, size=11, color=GREY, first=(k == 0), spacing=1.6)
    tf = tb(s, MARGIN, 404, W - 2 * MARGIN, 40)
    para(tf, "层间只有两个接口：UART 8 字节帧（FPGA → 底盘）与 UDP（FPGA ↔ 上位机）。"
             "任何一层单独换掉，其余两层不用改。", size=12, color=INK, first=True, spacing=1.5)


def s_kpi(prs, page):
    s = slide_new(prs)
    head(s, "系统指标：分辨率、并行度、资源、时序四维收敛", page)
    kpis(s, [("720p", "@60", "采集 = 分辨率", "1280×720，摄像头原生帧率"),
             ("96", "bit / 拍", "4 像素并行", "行内四像素并行，等效 18.75 MHz"),
             ("89.88", "%", "Slice 占用", "19070 / 21216"),
             ("+0.136", "ns", "Setup WNS", "0 条违例路径")], y=176)
    rect(s, MARGIN, 320, W - 2 * MARGIN, 0.9, fill=HAIR)
    sub = [("分辨率", "1280×720 @ 60 fps，MIPI 2-lane RAW10 原生采集"),
           ("并行度", "每拍四个像素，行内等效处理速率 18.75 MHz"),
           ("资源与时序", "布局布线后实测，WNS 为正、0 条违例路径")]
    w3 = (W - 2 * MARGIN - 2 * 24) / 3
    for i, (k, v) in enumerate(sub):
        x3 = MARGIN + i * (w3 + 24)
        t3 = tb(s, x3, 344, w3, 20)
        para(t3, k, size=11, bold=True, color=RED, first=True)
        t4 = tb(s, x3, 368, w3, 60)
        para(t4, v, size=11.5, color=GREY, first=True, spacing=1.5)
    callout(s, "四个数字同时成立才算收敛：只报分辨率不讲资源，或只讲资源不讲时序，都不构成验证。"
               "本页所有数字取自布局布线后的最终报告（phy_1/route_flow.status）。", y=444)


def s_hw(prs, page):
    s = slide_new(prs)
    head(s, "硬件与工具链", page)
    rows = [["部分", "型号 / 参数", "说明"],
            ["FPGA", "安路 PH1P35MDG324，速度等级 -3", "21216 slice / 108 ERAM / 40 DSP"],
            ["图像传感器", "SC500，MIPI 2-lane，RAW10", "1280×720 @ 60 fps"],
            ["显示", "HDMI 1280×720 @ 60", "75.002 MHz 像素时钟"],
            ["主控", "Infineon CYT4BB7", "双 Cortex-M7 @ 250 MHz"],
            ["通信", "百兆以太网 RGMII（UDP 6001/6002）；UART 115200 8N1", "遥测 / 调参 / 底盘"],
            ["开发工具", "Tang Dynasty 6.2.168116 / IAR EWARM", "综合 → 布局布线 → 烧录"],
            ["时钟", "MIPI 域 59.995 MHz；HDMI 域 75.002 MHz", "两个时钟不同源"]]
    table(s, rows, [1.05, 2.5, 1.75], y=132, h=330, fs=10.5)


def s_effort(prs, page):
    s = slide_new(prs)
    head(s, "代码规模：自研 RTL 约两万行，其余为厂商 IP", page)
    rows = [["内容", "文件数", "行数"],
            ["FPGA 自研 RTL（hdl_source 顶层）", "29", "约 20500"],
            ["　其中 ISP 核心 isp_top.v", "1", "3389（13 个模块）"],
            ["底盘应用层（car/project/code）", "14", "2042"],
            ["底盘启动与中断（car/project/user）", "4", "1396"],
            ["上位机 Python（host）", "6", "1856"],
            ["文档 Markdown（docs）", "5", "1445"]]
    table(s, rows, [2.4, 0.9, 1.4], y=132, h=250, fs=11)
    tf = tb(s, MARGIN, 400, W - 2 * MARGIN, 46)
    para(tf, "体积主要来自厂商 IP、加密核与字模 ROM：单个 TD 生成的除法器 IP 即 1300 KB、64000 行，"
             "不计入自研工作量。",
         size=11.5, color=GREY, first=True, spacing=1.5)


def s_pipeline(prs, page):
    s = slide_new(prs)
    head(s, "处理流水线：十二级，每拍四个像素", page)
    r1 = ["MIPI 接收", "CSI 解包", "RAW10 拼包", "AXI4-Stream\n40 bit"]
    r2 = ["Gamma + 饱和", "AWB 白平衡", "色阴影校正", "去马赛克"]
    r3 = ["边缘 / 卡通", "判色 + 连通域", "运动检测", "OSD + HDMI"]
    flow_row(s, r1, 146, h=56)
    flow_row(s, r2, 232, h=56, arrow=False)
    flow_row(s, r3, 318, h=56, arrow=False)
    # snake connectors
    for i, y in enumerate([146, 232]):
        ar = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Pt(842), Pt(y + 56), Pt(10), Pt(30))
        ar.shadow.inherit = False
        ar.fill.solid()
        ar.fill.fore_color.rgb = GREY2
        ar.line.fill.background()
    tf = tb(s, MARGIN, 400, W - 2 * MARGIN, 60)
    para(tf, "96 bit / 拍 = 4 像素 RGB888。行宽 1280 像素 = 320 拍，行内四像素并行；"
             "箭头是数据流向，每行到头向下折回。", size=11.5, color=GREY, first=True, spacing=1.5)
    para(tf, "两级流水（判色前置、跟踪入口）把最长的组合路径从 16.093 ns 劈成两段，"
             "这是 ISP 域能在 16.668 ns 周期内收敛的前提。", size=11.5, color=GREY, spacing=1.5)


def s_clock(prs, page):
    s = slide_new(prs)
    head(s, "双时钟域：两个时钟不同源，必须由帧缓存隔离", page)
    cards(s, [("频率与相位都不同",
               "MIPI 域 59.995 MHz（摄像头）、HDMI 域 75.002 MHz（显示）。两个时钟没有任何相位关系，"
               "直接对接必然出现撕裂。"),
              ("四帧缓冲轮转",
               "写指针每帧 +1，读指针 = 写指针 + 2 帧。读的永远是一整帧已经写完的数据，因此不存在半帧。"),
              ("每行 240 个字",
               "1280 × 24 bit ÷ 128 bit = 240；读写按行对齐，地址步进固定 +8。")],
          y=146, h=180, body_size=12.5, spacing=1.62)
    callout(s, "风险点在换指针的时机：若跟着摄像头帧边界换，就会在 HDMI 帧中间随机位置切缓冲，"
               "屏幕上表现为跳动的黑线。本项目把换指针放在显示 vsync 边界。", y=362)


def s_ddr(prs, page):
    s = slide_new(prs)
    head(s, "帧缓存寻址：每行 240 个字，读落后写两帧", page)
    rows = [["项", "数值", "出处"],
            ["每拍位宽", "128 bit = 16 字节", "data_96bit_to_128bit"],
            ["每行字数", "240 = 1280 × 24 ÷ 128", "video_in / video_out"],
            ["地址步进", "+8（地址单位 2 字节）", "O_ddr_user_addr"],
            ["每行地址跨度", "1920 单元 = 3840 字节", "240 × 8"],
            ["一帧跨度", "1,382,400 单元", "720 × 1920"],
            ["帧缓冲基址", "0 / 7M / 14M / 21M", "IMAGE_BASE_ADDR_0..3"],
            ["指针关系", "读 = 写 + 2（mod 4）", "S_video_in_wp / O_video_out_rp"]]
    table(s, rows, [1.3, 2.2, 2.2], y=132, h=290, fs=10.5)
    callout(s, "只要写指针与读指针恒差两帧，读写就永远不会落在同一帧上。", y=440)


def s_shade(prs, page):
    s = slide_new(prs)
    head(s, "色阴影补偿：椭圆八档系数，一个符号省 1664 slice", page)
    rows = [["zone", "0–1", "2–3", "4–5", "6–7", "8–9", "10–11", "12–13"],
            ["R 系数", "0", "−1", "−2", "−3", "−4", "−5", "−6"],
            ["B 系数", "0", "0", "−1", "−1", "−2", "−2", "−3"]]
    table(s, rows, [1.1, 1, 1, 1, 1, 1, 1.1, 1.1], y=136, h=110, fs=11,
          align=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 7)
    cards(s, [("几何：16:9 椭圆，不是正圆",
               "r² = dx² + 3·dy²，再取 zone = r² >> 16。中心是 zone 0，四角落在 zone 12。"
               "用正圆会在上下方向过度补偿。"),
              ("全非正系数：一个符号省一半逻辑",
               "旧表中心是 +3（正值），f_adj 就必须同时实现加法与减法两条路。改成全非正后，"
               "综合直接剪掉加法那半条，实测省 1664 个 slice。")],
          y=276, h=150)
    tf = tb(s, MARGIN, 444, W - 2 * MARGIN, 30)
    para(tf, "位置：色阴影 → AWB → Gamma。必须放在 AWB 之前，否则四周偏色会被 AWB 当成场景颜色平均掉。",
         size=11.5, color=GREY, first=True)


def s_judge(prs, page):
    s = slide_new(prs)
    head(s, "颜色判决：四条判据与一个绝对下限", page)
    rows = [["", "判据（以绿色为例）", "作用"],
            ["①", "g ≥ 亮度门（默认 45）", "排除暗噪声"],
            ["②", "g ≥ r 且 g ≥ b", "绿必须是最大通道，同时防止减法回绕"],
            ["③", "g − r ≥ m", "相对红余量"],
            ["④", "g − b ≥ m", "相对蓝余量"]]
    table(s, rows, [0.35, 2.4, 2.5], y=132, h=180, fs=11,
          align=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
    cards(s, [("门限可在线改：4 档比例",
               "level 0–3 对应 2/16、3/16、4/16、5/16，由 16 位调参字经以太网下发，"
               "比赛现场换光照不用重新编译。"),
              ("绝对下限 8 的由来",
               "m = max(g × level / 16, 8)。纯比例门限在暗处会塌到 2–3 个码值，噪声就能满足；"
               "加下限之后越暗越严——这正好是我们需要的方向。")],
          y=336, h=140)


def s_pixels(prs, page):
    s = slide_new(prs)
    head(s, "判决过程：五组像素的逐条验算", page)
    rows = [["场景", "4 像素平均后 RGB", "m = max(g/8, 8)", "g − r", "判定"],
            ["标准绿块", "(90, 190, 90)", "23", "100 ≥ 23", "绿"],
            ["淡绿，20% 饱和", "(140, 175, 140)", "21", "35 ≥ 21", "绿"],
            ["临界淡绿，11.8%", "(150, 170, 150)", "21", "20 < 21", "非绿"],
            ["暗部噪声", "(44, 50, 44)", "旧 6 → 新 8", "6", "旧误判，现已拒绝"],
            ["极暗", "(15, 25, 15)", "—", "—", "亮度门 25 < 45，先被排除"]]
    table(s, rows, [1.5, 1.5, 1.15, 1.1, 1.5], y=140, h=250, fs=11,
          align=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
    callout(s, "第四行即“暗场误检绿色”的根因：50 >> 3 = 6，而 g − r 恰好也是 6，"
               "旧代码 6 ≥ 6 成立，暗噪声即被判为绿色；加下限后 6 ≥ 8 不成立，正确拒绝。", y=414)


def s_limit(prs, page):
    s = slide_new(prs)
    head(s, "判据的三个已知限制与适用边界", page)
    cards(s, [("与 AWB 耦合",
               "判据在 RGB 空间，而 AWB 每帧都在改 R/B 增益。同一物体换个场景，判定结果可能变。"
               "试过搬到 YCbCr，定点下动态范围不够，红绿全丢。"),
              ("暗处档位失效",
               "比例门限在亮度低于 26 时全部被下限 8 盖住，四档效果一样。所以越暗越严，"
               "想放松也放松不了。"),
              ("看不见细结构",
               "判色前做了 4:1 水平平均，1–2 像素宽的细线会被平滑掉；包围盒精度也只能到 4 像素。")],
          y=146, h=180, body_size=12.5, spacing=1.62)
    callout(s, "本判据面向色块检测，不适用于通用目标检测；明确适用边界比笼统宣称准确率更可靠。", y=352)


def s_open(prs, page):
    s = slide_new(prs)
    head(s, "与开源 ISP 对比：LSC 与 AWB 是公认难点", page)
    rows = [["模块", "AMD mini-ISP", "Infinite-ISP", "本项目"],
            ["镜头阴影校正 LSC", "未实现", "标注 To Be Implemented", "椭圆八档，已实现"],
            ["自动白平衡 AWB", "未实现", "灰世界 / Norm2 / PCA", "灰世界，已实现"],
            ["自动曝光 AE", "未实现", "EV 律闭环", "偏亮/偏暗双门限闭环"],
            ["去马赛克", "Malvar 5×5", "Malvar 5×5", "双线性 4×2"],
            ["Gamma / 饱和度", "LUT / 无", "LUT / YUV 域", "四段折线 / RGB 域"]]
    table(s, rows, [1.5, 1.25, 1.75, 1.6], y=140, h=250, fs=10.5)
    callout(s, "AMD 官方 mini-ISP 里 LSC、AWB、AE 三个模块全部未实现；Infinite-ISP 的 LSC "
               "至今写着 To Be Implemented。我们做了这两块。", y=414)


def s_ccl(prs, page):
    s = slide_new(prs)
    head(s, "连通域分析：从颜色判定到目标定位", page)
    items = [("阈值框的毛病", "一片噪点、一条高光带都会被当成目标；同一个物体还会被拆成好几个框。"),
             ("连通域归并", "先判色，再按相邻关系归并成团，只有成团的区域才进入后续筛选。"),
             ("面积门 300 像素", "小于 300 像素的散点丢弃；大于 250000 的整片背景也丢弃。"),
             ("每色四条轨迹", "输出包围盒与质心，上位机与底盘拿到的是稳定坐标，而不是像素流。")]
    cards(s, items, y=146, h=166, body_size=12.5, spacing=1.62)
    callout(s, "判色之后、进连通域之前，还有一级水平三点中值（三点里至少两点为真），"
               "去掉孤立的单组命中，但不缩小长度 ≥2 的游程。", y=340)


def s_awb(prs, page):
    s = slide_new(prs)
    head(s, "AWB 实现：两通道共用除法器，以时间换面积", page)
    steps = [("统计", "灰度世界假设，每拍采 1 个像素并以 R+G+B<720 滤除过曝点，避免高光带偏平均。"),
             ("求增益", "需要 sum_g/sum_r 与 sum_g/sum_b 两次除法，而除法器是全设计最贵的组合逻辑。"),
             ("共用", "只做一个 48 位恢复余数除法器，R、B 两路分时复用，靠移位链里的任务标记区分归属。"),
             ("应用", "Q16 定点增益乘到每个像素上，帧末更新，1 帧延迟生效。")]
    w = (W - 2 * MARGIN - 3 * 18) / 4
    for i, (hd, body) in enumerate(steps):
        x = MARGIN + i * (w + 18)
        rect(s, x, 146, w, 186, fill=PANEL)
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Pt(x + 16), Pt(160), Pt(28), Pt(28))
        circ.shadow.inherit = False
        circ.fill.solid()
        circ.fill.fore_color.rgb = NAVY if i % 2 == 0 else RED
        circ.line.fill.background()
        tf = circ.text_frame
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        para(tf, str(i + 1), size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, first=True)
        tf2 = tb(s, x + 16, 202, w - 32, 24)
        para(tf2, hd, size=14, bold=True, color=NAVY, first=True)
        tf3 = tb(s, x + 16, 232, w - 32, 100)
        para(tf3, body, size=11, color=GREY, first=True, spacing=1.45)
    callout(s, "这是除判色之外第二处以结构换取资源的改动：用一次除法的时间换掉一个专用除法器。",
            y=372)


def s_loop(prs, page):
    s = slide_new(prs)
    head(s, "视觉闭环：8 字节帧驱动轮速指令", page)
    flow_row(s, ["FPGA\n输出 8 字节帧", "UART 115200\n接收中断", "锁定颜色\n偏差决策",
                 "Set_Car_Speed\n(vx, vy, vz)", "四轮 PID\n→ PWM"], 146, h=62)
    cards(s, [("麦克纳姆四轮独立闭环",
               "LF / RF / LB / RB 各一路 PWM + DIR 与正交编码器，支持全向平移与原地旋转。"),
              ("8 个 PID 环",
               "四轮速度（内环 1 ms）+ 角速度 / 角度 / 位置 X / Y（外环），含位置式与增量式。"),
              ("双向保护",
               "200 ms 收不到色块帧自动停车；色卡模式下按稳定颜色执行前进 / 后退 / 旋转。")],
          y=252, h=140)
    tf = tb(s, MARGIN, 424, W - 2 * MARGIN, 30)
    para(tf, "双 Cortex-M7 @ 250 MHz：CM7_0 承担 1 ms 定时中断与控制主循环，CM7_1 目前仅初始化后待机。",
         size=11.5, color=GREY, first=True)


def s_dual(prs, page):
    s = slide_new(prs)
    head(s, "底盘控制：1 ms 内环 + 视觉外环", page)
    top = ["视觉偏差\n（来自 FPGA）", "外环 PID\n角度 / 位置", "速度指令\nvx / vy / vz",
           "麦轮解算\n四轮目标速度"]
    flow_row(s, top, 146, h=62, gap=22)
    # inner loop runs right-to-left: PID -> PWM -> encoder
    down = ["正交编码器\n四轮测速", "PWM + 电机", "四轮速度 PID\n内环 1 ms"]
    flow_row(s, down, 300, h=62, gap=22, x=MARGIN + 60, w=W - 2 * MARGIN - 120,
             arrow_dir="left")
    # the link from the outer loop down into the inner loop
    dn = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Pt(722), Pt(212), Pt(9), Pt(80))
    dn.shadow.inherit = False
    dn.fill.solid()
    dn.fill.fore_color.rgb = GREY2
    dn.line.fill.background()
    # feedback: encoder -> wheel PID (drawn above the inner row)
    fb = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Pt(360), Pt(268), Pt(250), Pt(9))
    fb.shadow.inherit = False
    fb.fill.solid()
    fb.fill.fore_color.rgb = NAVY2
    fb.line.fill.background()
    tf = tb(s, 360, 246, 250, 16)
    para(tf, "编码器反馈 → 内环", size=10, color=NAVY2, align=PP_ALIGN.CENTER, first=True)
    tf2 = tb(s, MARGIN, 400, W - 2 * MARGIN, 60)
    para(tf2, "外环负责方向：角度与位置，周期长但决定航向；内环负责轮速：四轮速度，周期 1 ms。"
              "两级分离后，方向控制与速度控制互不干扰。", size=12, color=INK, first=True,
         spacing=1.5)


def s_result(prs, page):
    s = slide_new(prs)
    head(s, "时序与资源：布局布线后实测结果", page)
    rows = [["指标", "结果", "说明"],
            ["Slice", "19070 / 21216 = 89.88%", "逻辑占用"],
            ["ERAM", "80 / 108", "行缓冲与 FIFO"],
            ["DSP", "39 / 40", "乘法器，余量仅 1"],
            ["PLL", "4 / 6", "图像 / HDMI / DDR 多域"],
            ["Setup WNS", "+0.136 ns", "TNS 0，0 条违例"],
            ["Hold WNS", "+0.020 ns", "TNS 0，0 条违例"],
            ["图像主通路 Fmax", "60.53 MHz", "上行时钟 59.995 MHz，余量约 0.9%"]]
    table(s, rows, [1.35, 2, 2.5], y=132, h=300, fs=10.5,
          align=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
    tf = tb(s, MARGIN, 448, W - 2 * MARGIN, 26)
    para(tf, "第一轮布线 Setup 为 −0.231 ns，判为不合格并弃用；补 CDC 例外约束后重跑才收敛到这个结果。",
         size=11, color=GREY, first=True)


def s_bugs(prs, page):
    s = slide_new(prs)
    head(s, "三个典型缺陷的定位与修复", page)
    cards(s, [("饱和度下溢烧白",
               "10 位无符号减法，暗通道回绕到接近 1024，再被 >255 判真，直接烧成白。"
               "全色域 5.8% 的通道中招，青色 (20,200,200) 变成 (255,223,223)。加双向钳位修复。"),
              ("探针污染 AE 显示",
               "调试用的探针抢占了 OSD 的曝光字段，屏幕上看到的 AE 根本不是真值。已彻底移除，恢复真实读数。"),
              ("绿蓝索引互换",
               "垂直中值里打包顺序是 {g,r,b}（bit2 = g），取值却用了 [0] 和 [2]，绿蓝互换。"
               "已加位序注释锁住。")],
          y=146, h=214, body_size=12.5, spacing=1.66)


def s_practice(prs, page):
    s = slide_new(prs)
    head(s, "构建流程中的四个工程问题", page)
    cards(s, [("时序跑了两轮",
               "第一轮 Setup −0.231 ns，判为不合格弃用；补 CDC 例外约束后重跑，收敛到 +0.136 ns。"),
              (".al 会被覆盖",
               "TD 每次 Run 都用内存状态重写工程文件，磁盘上改的源文件清单会被冲掉。新增源文件必须走 GUI。"),
              ("BRAM 推断失败",
               "SYN-5105：RAM 访问放在带复位的 always 块里就推不出 BRAM，掉成分布式 RAM。"),
              ("编码与行尾",
               "CRLF/LF 混用会让按行号改文件的脚本整体错位，而搜索还能搜到，极难发现。")],
          y=146, h=214, body_size=12.5, spacing=1.66)


def s_dirs(prs, page):
    s = slide_new(prs)
    head(s, "工程结构：四个目录，四层结构", page)
    rows = [["目录", "层", "规模", "入口文件", "能否独立用"],
            ["fpga/", "感知", "269 个 / 17.3 MB", "TD 工程 .al", "TD 6.2 打开可构建"],
            ["car/", "控制", "48 个 / 852 KB", "cyt4bb7.eww", "IAR 打开，缺 SDK 不能编译"],
            ["host/", "监控", "49 个 / 552 KB", "server.py", "python 直接跑"],
            ["docs/", "文档", "6 个 / 476 KB", "MODULES.md", "直接打开"]]
    table(s, rows, [0.85, 0.7, 1.5, 1.6, 2.1], y=132, h=264, fs=11,
          align=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
    callout(s, "更换摄像头不影响底盘，更换底盘不影响上位机；层间仅保留两个接口：UART 8 字节帧与 UDP。",
            y=418)


def s_tasks(prs, page):
    s = slide_new(prs)
    head(s, "四个独立赛题模块：与主工程并行交付", page)
    rows = [["文件", "模块", "赛题", "关键设计"],
            ["24.2.v", "game_count", "游艺机计费", "四态机；set 在时钟下降沿采样，取周期中间避开抖动"],
            ["25.2.v", "traffic_button_ctrl", "交通灯 + 行人按键", "红 10 / 绿 10 / 黄 3 拍；18 拍冷却防连按"],
            ["lians.v", "pulse_cnt", "脉冲计数", "双边沿检测；使能上升沿开一轮"],
            ["test.v", "serial_lock", "串行密码锁", "四位缓冲 + 退格 + 重试上限 + 延时报警"]]
    table(s, rows, [0.8, 1.6, 1.4, 2.6], y=132, h=250, fs=11,
          align=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
    tf = tb(s, MARGIN, 404, W - 2 * MARGIN, 50)
    para(tf, "四个文件与主工程无实例化关系，独立综合与验证。结构自检全部通过："
             "begin/end 配平、行尾统一 CRLF、无 #延时 / initial / $display，可直接综合。",
         size=11.5, color=GREY, first=True, spacing=1.5)


def s_three(prs, page):
    s = slide_new(prs)
    head(s, "三点总结", page)
    items = [("01", "完整链路自主实现",
              "MIPI 采集 → ISP → 四路视觉算法 → 720p60 显示，不依赖软核 CPU 处理图像。"),
             ("02", "工程取重，不堆功能",
              "共用除法器、全非正系数表、连通域替代阈值框——每一项都有可量化的收益。"),
             ("03", "为现场留了可调余地",
              "判色门限与亮度门可经以太网在线调整，换场地不必重新编译烧录。")]
    w = (W - 2 * MARGIN - 2 * 22) / 3
    for i, (num, hd, body) in enumerate(items):
        x = MARGIN + i * (w + 22)
        rect(s, x, 146, w, 250, fill=PANEL if i else NAVY)
        tf = tb(s, x + 22, 168, w - 44, 40)
        para(tf, num, size=26, bold=True,
             color=RGBColor(0x33, 0x4E, 0x7C) if i == 0 else RED, first=True)
        rect(s, x + 22, 216, 30, 2, fill=WHITE if i == 0 else RED)
        tf2 = tb(s, x + 22, 236, w - 44, 26)
        para(tf2, hd, size=14, bold=True, color=WHITE if i == 0 else NAVY, first=True)
        tf3 = tb(s, x + 22, 270, w - 44, 110)
        para(tf3, body, size=11, color=RGBColor(0xC5, 0xCF, 0xDF) if i == 0 else GREY,
             first=True, spacing=1.5)


def closing(prs):
    s = slide_new(prs)
    rect(s, 0, 0, W, H, fill=NAVY)
    rect(s, MARGIN, 200, 62, 3, fill=RED)
    t = tb(s, MARGIN, 224, 620, 70)
    para(t, "谢谢，请评委指正", size=34, bold=True, color=WHITE, first=True)
    sb = tb(s, MARGIN, 310, 640, 70)
    para(sb, "现场演示：模式 0–7 按键切换 · 颜色追踪闭环底盘 · 上位机实时监控与在线调参",
         size=13, color=RGBColor(0xC5, 0xCF, 0xDF), first=True, spacing=1.5)


# ---------------------------------------------------------------- main
def build():
    prs = Presentation()
    prs.slide_width = Pt(W)
    prs.slide_height = Pt(H)

    cover(prs)
    p = 2
    agenda(prs, p); p += 1

    section(prs, "PART 01", "系统总览", "三层解耦，一套代码贯通感知与执行")
    s_arch(prs, p); p += 1
    s_kpi(prs, p); p += 1
    s_hw(prs, p); p += 1
    s_effort(prs, p); p += 1

    section(prs, "PART 02", "FPGA 图像流水线", "十二级流水，每拍四个像素")
    s_pipeline(prs, p); p += 1
    s_clock(prs, p); p += 1
    s_ddr(prs, p); p += 1
    s_shade(prs, p); p += 1

    section(prs, "PART 03", "核心算法", "颜色判决、连通域分析、面积取舍")
    s_judge(prs, p); p += 1
    s_pixels(prs, p); p += 1
    s_limit(prs, p); p += 1
    s_open(prs, p); p += 1
    s_ccl(prs, p); p += 1
    s_awb(prs, p); p += 1

    section(prs, "PART 04", "视觉闭环与底盘控制", "从像素到轮速，双核、四轮、八个 PID 环")
    s_loop(prs, p); p += 1
    s_dual(prs, p); p += 1

    section(prs, "PART 05", "结果与验证", "以报告数据为准，并说明未解决项")
    s_result(prs, p); p += 1
    s_bugs(prs, p); p += 1
    s_practice(prs, p); p += 1

    section(prs, "PART 06", "工程结构", "四个目录 · 两万行自研 RTL")
    s_dirs(prs, p); p += 1

    s_three(prs, p); p += 1
    closing(prs)

    total = len(prs.slides._sldIdLst)
    order = list(prs.slides)
    for slide, tf in _page_jobs:
        idx = order.index(slide) + 1
        tf.paragraphs[0].runs[0].text = "%02d / %d" % (idx, total)

    out_dir = os.path.dirname(OUT)
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    prs.save(OUT)
    print("slides:", total)
    print("saved :", OUT)
    print("size  :", os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
