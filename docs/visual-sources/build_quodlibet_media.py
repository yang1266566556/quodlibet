"""Generate Quodlibet light/dark SVG visual assets from real bundled data; Python stdlib only."""
from __future__ import annotations

import csv
import statistics
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "docs" / "media"

FONT_SANS = "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', 'Segoe UI', system-ui, sans-serif"
FONT_DISPLAY = "'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', Consolas, 'SFMono-Regular', monospace"


def esc(text: object) -> str:
    return escape(str(text))


def load_standardized_matrix() -> list[list[float]]:
    tsv_path = ROOT / "skills" / "r-academic-plots" / "examples" / "heatmap_demo.tsv"
    with tsv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    numeric = [[float(cell) for cell in row[1:]] for row in rows[1:]]
    cols = list(zip(*numeric))
    means = [statistics.mean(col) for col in cols]
    stdevs = [statistics.stdev(col) for col in cols]
    return [
        [(val - means[idx]) / stdevs[idx] for idx, val in enumerate(row)]
        for row in numeric
    ]


def z_to_hex(z: float, dark: bool) -> str:
    clamped = max(-1.6, min(1.6, z)) / 1.6
    if dark:
        low = (183, 108, 116)
        mid = (46, 58, 82)
        high = (56, 189, 248)
    else:
        low = (205, 122, 118)
        mid = (229, 232, 242)
        high = (67, 97, 168)
    left, right, ratio = (low, mid, clamped + 1.0) if clamped <= 0 else (mid, high, clamped)
    rgb = [round(a + (b - a) * ratio) for a, b in zip(left, right)]
    return "#" + "".join(f"{channel:02X}" for channel in rgb)


def theme_tokens(dark: bool) -> dict[str, str]:
    if dark:
        return {
            "bg0": "#0B1120",
            "bg1": "#0F172A",
            "bg2": "#131C31",
            "border": "#334155",
            "grid": "#334155",
            "grid_op": "0.42",
            "glow_a": "#14B8A6",
            "glow_b": "#818CF8",
            "glow_op": "0.09",
            "card0": "#1E293B",
            "card1": "#0F172A",
            "card_op0": "0.90",
            "card_op1": "0.94",
            "subbox": "#0B1324",
            "subbox_stroke": "#283548",
            "ink": "#F8FAFC",
            "ink2": "#CBD5E1",
            "muted": "#94A3B8",
            "strip_bg": "#1E293B",
            "strip_stroke": "#334155",
            "teal": "#2DD4BF",
            "teal_ink": "#5EEAD4",
            "teal_bg": "#134E4A",
            "teal_stroke": "#0D9488",
            "blue": "#38BDF8",
            "blue_ink": "#93C5FD",
            "blue_bg": "#1E3A8A",
            "blue_stroke": "#2563EB",
            "violet": "#A78BFA",
            "violet_ink": "#DDD6FE",
            "violet_bg": "#3B0764",
            "violet_stroke": "#7C3AED",
            "amber": "#FBBF24",
            "amber_ink": "#FDE68A",
            "amber_bg": "#451A03",
            "amber_stroke": "#D97706",
            "chip_bg": "#172033",
            "chip_stroke": "#334155",
            "page_bg": "#1E293B",
            "page_line": "#94A3B8",
        }
    return {
        "bg0": "#FAFBFD",
        "bg1": "#F3F6FB",
        "bg2": "#EEF4FF",
        "border": "#CBD5E1",
        "grid": "#CBD5E1",
        "grid_op": "0.52",
        "glow_a": "#0D9488",
        "glow_b": "#6366F1",
        "glow_op": "0.06",
        "card0": "#FFFFFF",
        "card1": "#F8FAFC",
        "card_op0": "0.97",
        "card_op1": "0.97",
        "subbox": "#F1F5F9",
        "subbox_stroke": "#E2E8F0",
        "ink": "#0F172A",
        "ink2": "#334155",
        "muted": "#64748B",
        "strip_bg": "#E2E8F0",
        "strip_stroke": "#CBD5E1",
        "teal": "#0F766E",
        "teal_ink": "#0F766E",
        "teal_bg": "#CCFBF1",
        "teal_stroke": "#5EEAD4",
        "blue": "#1D4ED8",
        "blue_ink": "#1D4ED8",
        "blue_bg": "#DBEAFE",
        "blue_stroke": "#93C5FD",
        "violet": "#6D28D9",
        "violet_ink": "#6D28D9",
        "violet_bg": "#EDE9FE",
        "violet_stroke": "#C4B5FD",
        "amber": "#B45309",
        "amber_ink": "#B45309",
        "amber_bg": "#FEF3C7",
        "amber_stroke": "#FCD34D",
        "chip_bg": "#FFFFFF",
        "chip_stroke": "#CBD5E1",
        "page_bg": "#FFFFFF",
        "page_line": "#64748B",
    }


def build_hero_svg(z_matrix: list[list[float]], dark: bool) -> str:
    t = theme_tokens(dark)
    pill_fill_op = "0.60" if dark else "1.0"

    # Build 6x5 heatmap cells inside Card 2 visual box
    heat_cells: list[str] = []
    cell_w, cell_h, gap = 17.0, 10.2, 1.8
    start_x, start_y = 12.0, 9.0
    for r_idx, row in enumerate(z_matrix):
        for c_idx, z_val in enumerate(row):
            cx = start_x + c_idx * (cell_w + gap)
            cy = start_y + r_idx * (cell_h + gap)
            color = z_to_hex(z_val, dark)
            heat_cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" rx="2" fill="{color}"/>'
            )

    # Build 3 page thumbnails inside Card 3 visual box
    pages_svg: list[str] = []
    for idx in range(3):
        px = 12 + idx * 41
        py = 11
        stroke = t["violet_stroke"] if idx == 2 else t["chip_stroke"]
        pages_svg.append(
            f'<rect x="{px}" y="{py}" width="35" height="64" rx="4" fill="{t["page_bg"]}" stroke="{stroke}" stroke-width="1.1"/>'
            f'<text x="{px + 5}" y="{py + 12}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">P{idx + 1}</text>'
        )
        if idx < 2:
            for line_i, width in enumerate((23, 18, 24, 16, 21)):
                ly = py + 21 + line_i * 8
                pages_svg.append(
                    f'<line x1="{px + 5}" y1="{ly}" x2="{px + 5 + width}" y2="{ly}" stroke="{t["page_line"]}" stroke-width="2" stroke-linecap="round"/>'
                )
        else:
            pages_svg.append(
                f'<rect x="{px + 5}" y="{py + 19}" width="25" height="10" rx="2" fill="{t["teal"]}" fill-opacity="0.8"/>'
                f'<rect x="{px + 5}" y="{py + 33}" width="18" height="10" rx="2" fill="{t["blue"]}" fill-opacity="0.8"/>'
                f'<rect x="{px + 5}" y="{py + 47}" width="25" height="10" rx="2" fill="{t["violet"]}" fill-opacity="0.85"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 416" width="1200" height="416" role="img" aria-label="Quodlibet：个人 Agent 技能、科研工具与奇思造物工坊">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="55%" stop-color="{t["bg1"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <linearGradient id="brandGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["teal"]}"/>
      <stop offset="55%" stop-color="{t["blue"]}"/>
      <stop offset="100%" stop-color="{t["violet"]}"/>
    </linearGradient>
    <linearGradient id="cardBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card0"]}" stop-opacity="{t["card_op0"]}"/>
      <stop offset="100%" stop-color="{t["card1"]}" stop-opacity="{t["card_op1"]}"/>
    </linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t["grid"]}" stroke-width="0.65" stroke-opacity="{t["grid_op"]}"/>
    </pattern>
  </defs>

  <!-- Outer Blueprint Canvas -->
  <rect x="2" y="2" width="1196" height="412" rx="22" fill="url(#bg)" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="2" y="2" width="1196" height="412" rx="22" fill="url(#grid)"/>

  <!-- Ambient Glows -->
  <circle cx="150" cy="76" r="170" fill="{t["glow_a"]}" fill-opacity="{t["glow_op"]}"/>
  <circle cx="1030" cy="340" r="195" fill="{t["glow_b"]}" fill-opacity="{t["glow_op"]}"/>

  <!-- Left Column: Brand Wordmark, Etymology & Shelf Taxonomy -->
  <rect x="46" y="34" width="346" height="28" rx="14" fill="{t["teal_bg"]}" fill-opacity="{pill_fill_op}" stroke="{t["teal_stroke"]}" stroke-opacity="0.65" stroke-width="1"/>
  <circle cx="63" cy="48" r="4.5" fill="{t["teal"]}"/>
  <text x="77" y="52.5" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["teal_ink"]}" letter-spacing="0.7">OPEN ATELIER  ·  SKILLS &amp; CONTRAPTIONS</text>

  <text x="44" y="116" font-family="{FONT_DISPLAY}" font-size="56" font-weight="800" fill="{t["ink"]}" letter-spacing="-1.4">Quodlibet</text>
  <text x="47" y="145" font-family="{FONT_MONO}" font-size="13" font-weight="600" fill="url(#brandGrad)">quod·li·bet  /ˈkwɒdlɪbɛt/  ·  Latin: “whatever pleases”</text>

  <text x="46" y="182" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["ink"]}">个人 Agent 技能、科研工具与奇思造物工坊</text>
  <text x="46" y="212" font-family="{FONT_SANS}" font-size="13.5" fill="{t["ink2"]}">收纳<tspan font-weight="700" fill="{t["ink"]}">自包含的 Agent Skills</tspan>、<tspan font-weight="700" fill="{t["ink"]}">确定性校验脚本</tspan>与<tspan font-weight="700" fill="{t["ink"]}">兴之所至的实验原型</tspan>。</text>
  <text x="46" y="236" font-family="{FONT_SANS}" font-size="13.5" fill="{t["muted"]}">每件造物独立成篇、明示能力边界 —— 按需单取，随手入架，自由生长。</text>

  <!-- 3 Extensible Shelf Archetypes (No hardcoded item count) -->
  <g transform="translate(46, 260)">
    <rect x="0" y="0" width="152" height="74" rx="13" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <text x="14" y="23" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["teal"]}">SHELF · SKILLS</text>
    <text x="14" y="45" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{t["ink"]}">Agent 技能卡带</text>
    <text x="14" y="63" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">SKILL.md + 可复核脚本</text>

    <rect x="164" y="0" width="152" height="74" rx="13" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <text x="178" y="23" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["blue"]}">SHELF · TOOLS</text>
    <text x="178" y="45" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{t["ink"]}">科研与工程小工具</text>
    <text x="178" y="63" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">探针 · 绘图 · 静态审计</text>

    <rect x="328" y="0" width="152" height="74" rx="13" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <text x="342" y="23" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["violet"]}">SHELF · CURIOSA</text>
    <text x="342" y="45" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{t["ink"]}">野生脑洞与原型</text>
    <text x="342" y="63" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">即兴实验 · 开放插槽</text>
  </g>

  <!-- Host Strip -->
  <g transform="translate(46, 349)">
    <rect x="0" y="0" width="480" height="35" rx="10" fill="{t["strip_bg"]}" fill-opacity="0.72" stroke="{t["strip_stroke"]}" stroke-width="1"/>
    <text x="15" y="22" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["ink2"]}">Hosts:  Codex  ·  Claude Code  ·  Cursor  ·  Antigravity  ·  CLI</text>
  </g>

  <!-- ================= RIGHT 2x2 MODULAR BENTO RACK ================= -->

  <!-- Bento 1 (Top-Left): Model Audit Gate -->
  <g transform="translate(552, 34)">
    <rect x="0" y="0" width="294" height="167" rx="16" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="14" y="14" width="84" height="21" rx="6" fill="{t["teal_bg"]}" fill-opacity="{pill_fill_op}"/>
    <text x="22" y="28.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["teal_ink"]}">ALP AUDIT</text>
    <text x="108" y="29" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{t["ink"]}">静态盘点 ≠ 运行验收</text>

    <g transform="translate(14, 44)">
      <rect x="0" y="0" width="266" height="86" rx="10" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
      <rect x="10" y="15" width="68" height="56" rx="8" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="21" y="39" font-family="{FONT_MONO}" font-size="16" font-weight="800" fill="{t["teal"]}">.alp</text>
      <text x="18" y="57" font-family="{FONT_MONO}" font-size="9" fill="{t["muted"]}">XML / Refs</text>

      <path d="M 83 43 H 101 M 97 39 L 102 43 L 97 47" fill="none" stroke="{t["teal"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

      <rect x="107" y="15" width="72" height="56" rx="8" fill="{t["chip_bg"]}" stroke="{t["teal_stroke"]}" stroke-width="1"/>
      <text x="116" y="37" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["ink"]}">Static</text>
      <text x="116" y="56" font-family="{FONT_SANS}" font-size="10" fill="{t["muted"]}">对象清单</text>

      <text x="186" y="48" font-family="{FONT_MONO}" font-size="16" font-weight="800" fill="{t["amber"]}">≠</text>

      <rect x="203" y="15" width="53" height="56" rx="8" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-dasharray="3 2" stroke-width="1"/>
      <text x="214" y="37" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["ink"]}">IDE</text>
      <text x="210" y="56" font-family="{FONT_SANS}" font-size="10" fill="{t["muted"]}">真机跑通</text>
    </g>
    <text x="15" y="151" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">anylogic-native-modeling · 严守静态与仿真边界</text>
  </g>

  <!-- Bento 2 (Top-Right): Scientific Plotting Matrix -->
  <g transform="translate(862, 34)">
    <rect x="0" y="0" width="294" height="167" rx="16" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="14" y="14" width="92" height="21" rx="6" fill="{t["blue_bg"]}" fill-opacity="{pill_fill_op}"/>
    <text x="22" y="28.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["blue_ink"]}">R · GGPLOT2</text>
    <text x="115" y="29" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{t["ink"]}">零私库出版级出图</text>

    <g transform="translate(14, 44)">
      <rect x="0" y="0" width="266" height="86" rx="10" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
      {"".join(heat_cells)}
      <text x="118" y="25" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["ink"]}">6 × 5 Demo TSV</text>
      <text x="118" y="43" font-family="{FONT_SANS}" font-size="10.5" fill="{t["muted"]}">按列 Z-score 标准化</text>
      <rect x="118" y="54" width="58" height="20" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="126" y="67.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["blue"]}">-clean</text>
      <rect x="182" y="54" width="74" height="20" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="189" y="67.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["teal"]}">-annotated</text>
    </g>
    <text x="15" y="151" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">r-academic-plots · 自带学术主题与多配色画廊</text>
  </g>

  <!-- Bento 3 (Bottom-Left): Document Text-Layer Probe -->
  <g transform="translate(552, 217)">
    <rect x="0" y="0" width="294" height="167" rx="16" fill="url(#cardBg)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="14" y="14" width="84" height="21" rx="6" fill="{t["violet_bg"]}" fill-opacity="{pill_fill_op}"/>
    <text x="22" y="28.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["violet_ink"]}">PDF PROBE</text>
    <text x="108" y="29" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{t["ink"]}">先探文字层，再定路线</text>

    <g transform="translate(14, 44)">
      <rect x="0" y="0" width="266" height="86" rx="10" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
      {"".join(pages_svg)}
      <path d="M 136 30 H 154 M 150 26 L 155 30 L 150 34" fill="none" stroke="{t["teal"]}" stroke-width="1.6" stroke-linecap="round"/>
      <path d="M 136 58 H 154 M 150 54 L 155 58 L 150 62" fill="none" stroke="{t["violet"]}" stroke-width="1.6" stroke-linecap="round"/>
      <rect x="160" y="17" width="96" height="24" rx="6" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="168" y="32.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["teal"]}">text · 保留页码</text>
      <rect x="160" y="47" width="96" height="24" rx="6" fill="{t["chip_bg"]}" stroke="{t["violet_stroke"]}" stroke-width="1"/>
      <text x="168" y="62.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["violet"]}">render · 看原页</text>
    </g>
    <text x="15" y="151" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">pdf-to-notes · 区分无文字层与空白，渲染非 OCR</text>
  </g>

  <!-- Bento 4 (Bottom-Right): Open Expansion Slot [N+1] -->
  <g transform="translate(862, 217)">
    <rect x="0" y="0" width="294" height="167" rx="16" fill="url(#cardBg)" stroke="{t["amber_stroke"]}" stroke-opacity="0.85" stroke-width="1.4" stroke-dasharray="7 5"/>
    <rect x="14" y="14" width="96" height="21" rx="6" fill="{t["amber_bg"]}" fill-opacity="{pill_fill_op}"/>
    <text x="22" y="28.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["amber_ink"]}">SLOT [N + 1]</text>
    <text x="120" y="29" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{t["ink"]}">持续生长的开放插槽</text>

    <g transform="translate(14, 44)">
      <rect x="0" y="0" width="266" height="86" rx="10" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-dasharray="4 3" stroke-width="1"/>
      <circle cx="42" cy="43" r="22" fill="{t["amber_bg"]}" fill-opacity="0.45" stroke="{t["amber_stroke"]}" stroke-width="1.2" stroke-dasharray="3 2"/>
      <path d="M 42 34 V 52 M 33 43 H 51" stroke="{t["amber"]}" stroke-width="2.4" stroke-linecap="round"/>

      <rect x="78" y="12" width="176" height="19" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="87" y="25" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["ink2"]}">+ New Agent Skill / Rule</text>

      <rect x="78" y="34" width="176" height="19" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="87" y="47" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["ink2"]}">+ Standalone CLI / Script</text>

      <rect x="78" y="56" width="176" height="19" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>
      <text x="87" y="69" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["ink2"]}">+ Whimsical Prototype</text>
    </g>
    <text x="15" y="151" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">即插即用 · 新增独立目录并在货架总表登记一行</text>
  </g>
</svg>
'''


def build_flow_svg(dark: bool) -> str:
    t = theme_tokens(dark)
    pill_op = "0.60" if dark else "1.0"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 182" width="1200" height="182" role="img" aria-label="Quodlibet 模块取用、核验门控与货架扩容流程">
  <defs>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg1"]}"/>
    </linearGradient>
    <linearGradient id="fcard" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card0"]}" stop-opacity="{t["card_op0"]}"/>
      <stop offset="100%" stop-color="{t["card1"]}" stop-opacity="{t["card_op1"]}"/>
    </linearGradient>
  </defs>

  <rect x="2" y="2" width="1196" height="178" rx="18" fill="url(#fbg)" stroke="{t["border"]}" stroke-width="1.4"/>

  <!-- Step 1 -->
  <g transform="translate(26, 22)">
    <rect x="0" y="0" width="352" height="138" rx="14" fill="url(#fcard)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="16" y="15" width="110" height="22" rx="6" fill="{t["teal_bg"]}" fill-opacity="{pill_op}"/>
    <text x="25" y="30" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["teal_ink"]}">01 · PICK ONE</text>
    <text x="138" y="30.5" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="{t["ink"]}">按手头问题单件取用</text>
    <text x="16" y="59" font-family="{FONT_SANS}" font-size="12.5" fill="{t["ink2"]}">模块之间零串行耦合，无需为单个脚本配置整仓环境。</text>
    <text x="16" y="80" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">直接运行对应脚本，或仅复制所需的单个子目录。</text>
    <rect x="16" y="96" width="320" height="26" rx="7" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
    <text x="28" y="113" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["teal"]}">skills/&lt;name&gt;/   ·   tools/   ·   lab/</text>
  </g>

  <!-- Connector 1 -->
  <path d="M 388 91 H 414 M 409 86 L 415 91 L 409 96" fill="none" stroke="{t["teal"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Step 2 -->
  <g transform="translate(424, 22)">
    <rect x="0" y="0" width="352" height="138" rx="14" fill="url(#fcard)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="16" y="15" width="122" height="22" rx="6" fill="{t["blue_bg"]}" fill-opacity="{pill_op}"/>
    <text x="25" y="30" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["blue_ink"]}">02 · PROBE GATE</text>
    <text x="150" y="30.5" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="{t["ink"]}">探针先行与诚实边界</text>
    <text x="16" y="59" font-family="{FONT_SANS}" font-size="12.5" fill="{t["ink2"]}">内置公开合成样本，克隆即验；严分静态检查与真机运行。</text>
    <text x="16" y="80" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">脚本输出可追溯证据（页码、对象清单、净图与带注图）。</text>
    <rect x="16" y="96" width="320" height="26" rx="7" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
    <text x="28" y="113" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["blue"]}">probe / inspect / smoke_test  →  Verified</text>
  </g>

  <!-- Connector 2 -->
  <path d="M 786 91 H 812 M 807 86 L 813 91 L 807 96" fill="none" stroke="{t["blue"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Step 3 -->
  <g transform="translate(822, 22)">
    <rect x="0" y="0" width="352" height="138" rx="14" fill="url(#fcard)" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="16" y="15" width="124" height="22" rx="6" fill="{t["violet_bg"]}" fill-opacity="{pill_op}"/>
    <text x="25" y="30" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["violet_ink"]}">03 · PLUG &amp; GROW</text>
    <text x="152" y="30.5" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="{t["ink"]}">挂载至 Agent 或上架新作</text>
    <text x="16" y="59" font-family="{FONT_SANS}" font-size="12.5" fill="{t["ink2"]}">支持放入各宿主技能目录或通过 GitHub CLI 按名安装。</text>
    <text x="16" y="80" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">新增想法按自包含目录落盘，在首页货架总表补一行即可。</text>
    <rect x="16" y="96" width="320" height="26" rx="7" fill="{t["subbox"]}" stroke="{t["subbox_stroke"]}" stroke-width="1"/>
    <text x="28" y="113" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["violet"]}">gh skill install yang1266566556/quodlibet ...</text>
  </g>
</svg>
'''


def main() -> None:
    MEDIA.mkdir(parents=True, exist_ok=True)
    z_matrix = load_standardized_matrix()
    (MEDIA / "hero-light.svg").write_text(build_hero_svg(z_matrix, dark=False), encoding="utf-8")
    (MEDIA / "hero-dark.svg").write_text(build_hero_svg(z_matrix, dark=True), encoding="utf-8")
    (MEDIA / "workshop-flow-light.svg").write_text(build_flow_svg(dark=False), encoding="utf-8")
    (MEDIA / "workshop-flow-dark.svg").write_text(build_flow_svg(dark=True), encoding="utf-8")


if __name__ == "__main__":
    main()
