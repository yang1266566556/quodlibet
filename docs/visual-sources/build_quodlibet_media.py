"""Build Quodlibet's animated SVG masthead, keycap pills, and clickable cartridge strips.

Pure Python standard library only. Uses native CSS @keyframes inside SVG (with
prefers-reduced-motion support) so GitHub renders smooth 60fps micro-motion.
Add a new entry to CARTRIDGES and re-run whenever a new item joins the repo.
"""
from __future__ import annotations

import csv
import statistics
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "docs" / "media"
CARDS_DIR = MEDIA / "cards"
PILLS_DIR = MEDIA / "pills"

FONT_SANS = "'Inter', 'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', system-ui, sans-serif"
FONT_DISPLAY = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, monospace"


CARTRIDGES: list[dict[str, str]] = [
    {
        "slot": "01",
        "slug": "anylogic-native-modeling",
        "runtime": "PYTHON 3 · ANYLOGIC 8.9",
        "summary": "盘点 .alp 道路对象、车道引用与资源路径 —— 先取静态审计证据，严分静态检查与真机仿真验收",
        "command": "python skills/anylogic-native-modeling/scripts/inspect_model.py model.alp --json",
        "accent_key": "klein",
        "viz": "alp",
        "cta": "OPEN SKILL ↗",
    },
    {
        "slot": "02",
        "slug": "r-academic-plots",
        "runtime": "R · GGPLOT2 · STANDALONE",
        "summary": "内置学术主题、五套色板与合成数据，零私人书库依赖同步导出 -clean 净图与 -annotated 说明图",
        "command": "Rscript --vanilla skills/r-academic-plots/scripts/render_heatmap_gallery.R --output=output/heatmaps",
        "accent_key": "mint",
        "viz": "matrix",
        "cta": "OPEN SKILL ↗",
    },
    {
        "slot": "03",
        "slug": "pdf-to-notes",
        "runtime": "PYTHON 3 · PYMUPDF / POPPLER",
        "summary": "先按页 probe 文字层再分流抽取、原页渲染与局部放大 —— 保留 ## pN 页码锚点，渲染不冒充 OCR",
        "command": "python skills/pdf-to-notes/scripts/pdf_tools.py probe docs/media/field-notes.pdf",
        "accent_key": "vermilion",
        "viz": "pages",
        "cta": "OPEN SKILL ↗",
    },
]


def esc(value: object) -> str:
    return escape(str(value))


def load_z_matrix() -> list[list[float]]:
    tsv_path = ROOT / "skills" / "r-academic-plots" / "examples" / "heatmap_demo.tsv"
    with tsv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    values = [[float(cell) for cell in row[1:]] for row in rows[1:]]
    cols = list(zip(*values))
    means = [statistics.mean(c) for c in cols]
    stdevs = [statistics.stdev(c) for c in cols]
    return [
        [(val - means[i]) / stdevs[i] for i, val in enumerate(row)]
        for row in values
    ]


def palette(dark: bool) -> dict[str, str]:
    if dark:
        return {
            "chassis": "#09090D",
            "surface": "#0E0F16",
            "recess": "#06060A",
            "border": "#242636",
            "hairline": "#1B1D2B",
            "ink": "#F4F5FA",
            "ink2": "#B4B8CC",
            "muted": "#686D85",
            "klein": "#4758FF",
            "klein_bg": "#14183E",
            "klein_ink": "#8E9BFF",
            "mint": "#2EE6B8",
            "mint_bg": "#0D2923",
            "mint_ink": "#6BF5D1",
            "vermilion": "#FF5A26",
            "vermilion_bg": "#31150D",
            "vermilion_ink": "#FF9470",
            "key_bg": "#151724",
            "key_border": "#2D3148",
            "pulse_hi": "#FFFFFF",
        }
    return {
        "chassis": "#FAFAFC",
        "surface": "#FFFFFF",
        "recess": "#F1F2F7",
        "border": "#DCDCE6",
        "hairline": "#E6E7F0",
        "ink": "#0A0A0F",
        "ink2": "#2E3140",
        "muted": "#6B7086",
        "klein": "#2938FF",
        "klein_bg": "#EBEEFF",
        "klein_ink": "#202EE0",
        "mint": "#009E73",
        "mint_bg": "#E3F8F1",
        "mint_ink": "#007A58",
        "vermilion": "#EB4310",
        "vermilion_bg": "#FFEBE5",
        "vermilion_ink": "#C93306",
        "key_bg": "#FFFFFF",
        "key_border": "#CFCFD9",
        "pulse_hi": "#FFFFFF",
    }


def led_color(z_val: float, dark: bool) -> str:
    u = max(-1.6, min(1.6, z_val)) / 1.6
    if dark:
        low = (255, 90, 38)
        mid = (36, 40, 62)
        high = (71, 88, 255) if u < 0.65 else (46, 230, 184)
    else:
        low = (235, 67, 16)
        mid = (214, 217, 228)
        high = (41, 56, 255)
    a, b, f = (low, mid, u + 1.0) if u <= 0 else (mid, high, u)
    rgb = [round(x + (y - x) * f) for x, y in zip(a, b)]
    return "#" + "".join(f"{c:02X}" for c in rgb)


def build_masthead(z_matrix: list[list[float]], dark: bool) -> str:
    p = palette(dark)
    leds: list[str] = []
    for r_i, row in enumerate(z_matrix):
        for c_i, z_val in enumerate(row):
            cx = 898 + c_i * 20
            cy = 63 + r_i * 13
            delay = (r_i * 0.18 + c_i * 0.32) % 3.2
            cls = ' class="led"' if abs(z_val) > 0.55 else ""
            style = f' style="animation-delay:{delay:.2f}s"' if cls else ""
            leds.append(
                f'<rect x="{cx}" y="{cy}" width="13" height="8.5" rx="2" fill="{led_color(z_val, dark)}"{cls}{style}/>'
            )

    bars: list[str] = []
    for idx, h in enumerate((10, 16, 7, 16, 12, 16, 6, 14, 16, 9, 16, 11, 16)):
        bx = 1018 + idx * 8
        delay = (idx * 0.21) % 2.4
        bars.append(
            f'<line x1="{bx}" y1="{132 - h}" x2="{bx}" y2="132" stroke="{p["muted"]}" stroke-opacity="0.55" stroke-width="2" class="eq" style="animation-delay:{delay:.2f}s"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 204" width="1200" height="204" role="img" aria-label="QUODLIBET — Agent skills, research scripts, and experimental contraptions">
  <style>
    @keyframes waveFlow {{
      0% {{ stroke-dashoffset: 96; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes ledBreathe {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.38; }}
    }}
    @keyframes ringPulse {{
      0%, 100% {{ transform: scale(1); opacity: 0.95; }}
      50% {{ transform: scale(1.22); opacity: 0.45; }}
    }}
    .flow-a {{ stroke-dasharray: 16 80; animation: waveFlow 3.0s linear infinite; }}
    .flow-b {{ stroke-dasharray: 16 80; animation: waveFlow 3.6s linear infinite reverse; }}
    .flow-c {{ stroke-dasharray: 12 84; animation: waveFlow 2.6s linear infinite; }}
    .led {{ animation: ledBreathe 3.2s ease-in-out infinite; }}
    .eq {{ animation: ledBreathe 2.2s ease-in-out infinite; }}
    .node-center {{ transform-origin: 42px 42px; animation: ringPulse 2.8s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-a, .flow-b, .flow-c, .led, .eq, .node-center {{ animation: none !important; }}
    }}
  </style>

  <rect x="1" y="1" width="1198" height="202" rx="12" fill="{p["chassis"]}" stroke="{p["border"]}" stroke-width="1.5"/>

  <!-- Top Machined Registration Rail -->
  <line x1="1" y1="31" x2="1199" y2="31" stroke="{p["hairline"]}" stroke-width="1"/>
  <circle cx="24" cy="16" r="3.2" fill="{p["klein"]}"/>
  <circle cx="36" cy="16" r="3.2" fill="{p["mint"]}" class="led"/>
  <circle cx="48" cy="16" r="3.2" fill="{p["vermilion"]}"/>
  <text x="66" y="20" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{p["muted"]}" letter-spacing="1.2">QUODLIBET // MODULAR INSTRUMENT RACK</text>
  <text x="1174" y="20" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{p["muted"]}" letter-spacing="1">LATIN: QUOD + LIBET  [OPEN EDITION]</text>

  <!-- Left Polyphonic Counterpoint Emblem (3 Crossing Animated Voices) -->
  <g transform="translate(26, 48)">
    <rect x="0" y="0" width="84" height="84" rx="14" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.3"/>
    <path d="M 15 23 C 38 23, 44 61, 69 61" fill="none" stroke="{p["klein"]}" stroke-opacity="0.35" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 15 61 C 38 61, 44 23, 69 23" fill="none" stroke="{p["vermilion"]}" stroke-opacity="0.35" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 15 42 H 69" fill="none" stroke="{p["mint"]}" stroke-opacity="0.35" stroke-width="2.6" stroke-linecap="round"/>

    <path d="M 15 23 C 38 23, 44 61, 69 61" fill="none" stroke="{p["klein"]}" stroke-width="3.4" stroke-linecap="round" class="flow-a"/>
    <path d="M 15 61 C 38 61, 44 23, 69 23" fill="none" stroke="{p["vermilion"]}" stroke-width="3.4" stroke-linecap="round" class="flow-b"/>
    <path d="M 15 42 H 69" fill="none" stroke="{p["mint"]}" stroke-width="2.8" stroke-linecap="round" class="flow-c"/>

    <circle cx="15" cy="23" r="3.2" fill="{p["klein"]}"/>
    <circle cx="69" cy="61" r="3.2" fill="{p["klein"]}"/>
    <circle cx="15" cy="61" r="3.2" fill="{p["vermilion"]}"/>
    <circle cx="69" cy="23" r="3.2" fill="{p["vermilion"]}"/>
    <circle cx="42" cy="42" r="4.2" fill="{p["chassis"]}" stroke="{p["mint"]}" stroke-width="2.4" class="node-center"/>
  </g>

  <!-- Wordmark + Phonetic Gloss -->
  <text x="130" y="94" font-family="{FONT_DISPLAY}" font-size="48" font-weight="900" fill="{p["ink"]}" letter-spacing="1.6">QUODLIBET</text>
  <rect x="466" y="66" width="252" height="25" rx="5" fill="{p["klein_bg"]}" stroke="{p["klein"]}" stroke-opacity="0.45" stroke-width="1"/>
  <text x="478" y="83" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{p["klein_ink"]}">/ˈkwɒdlɪbɛt/ · whatever pleases</text>

  <text x="132" y="127" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" fill="{p["ink2"]}">即插即用的 Agent 技能卡带、确定性科研脚本与兴之所至的奇思造物架</text>

  <!-- Right Recessed LED Matrix Bay (6x5 Real Z-score Array with Breathing LEDs) -->
  <rect x="880" y="46" width="294" height="98" rx="10" fill="{p["recess"]}" stroke="{p["border"]}" stroke-width="1.2"/>
  {"".join(leds)}
  <text x="1018" y="69" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{p["klein_ink"]}">SIGNAL // LIVE</text>
  <text x="1018" y="85" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{p["ink2"]}">COUPLING: NONE</text>
  <text x="1018" y="101" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{p["mint_ink"]}">BAYS: EXTENSIBLE</text>
  {"".join(bars)}

  <!-- Bottom Technical Spec Strip -->
  <line x1="1" y1="160" x2="1199" y2="160" stroke="{p["hairline"]}" stroke-width="1"/>
  <rect x="26" y="176" width="7" height="7" rx="1.5" fill="{p["klein"]}"/>
  <text x="40" y="183.5" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{p["ink2"]}">SELF-CONTAINED CARTRIDGES</text>

  <rect x="256" y="176" width="7" height="7" rx="1.5" fill="{p["mint"]}"/>
  <text x="270" y="183.5" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{p["ink2"]}">EXPLICIT VERIFICATION GATES</text>

  <rect x="504" y="176" width="7" height="7" rx="1.5" fill="{p["vermilion"]}"/>
  <text x="518" y="183.5" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{p["ink2"]}">CODEX · CLAUDE CODE · CURSOR · ANTIGRAVITY · CLI</text>

  <text x="1174" y="183.5" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{p["muted"]}">CLICK ANY CARTRIDGE BELOW ↓</text>
</svg>
'''


def build_keycap(label: str, dot_key: str | None, width: int, dark: bool) -> str:
    p = palette(dark)
    dot_svg = ""
    text_x = width // 2
    anchor = "middle"
    if dot_key:
        dot_svg = f'<circle cx="16" cy="16" r="3.8" fill="{p[dot_key]}"/>'
        text_x = 28
        anchor = "start"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 32" width="{width}" height="32" role="img" aria-label="{esc(label)}">
  <rect x="1" y="1" width="{width - 2}" height="30" rx="7" fill="{p["key_bg"]}" stroke="{p["key_border"]}" stroke-width="1.2"/>
  {dot_svg}
  <text x="{text_x}" y="20" text-anchor="{anchor}" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{p["ink"]}" letter-spacing="0.5">{esc(label)}</text>
</svg>
'''


def build_mini_viz(kind: str, z_matrix: list[list[float]], p: dict[str, str], dark: bool) -> str:
    if kind == "alp":
        return f'''
    <g transform="translate(876, 17)">
      <rect x="0" y="0" width="154" height="82" rx="8" fill="{p["recess"]}" stroke="{p["border"]}" stroke-width="1"/>
      <rect x="10" y="21" width="44" height="40" rx="5" fill="{p["surface"]}" stroke="{p["klein"]}" stroke-width="1.1"/>
      <text x="17" y="40" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{p["klein_ink"]}">.alp</text>
      <text x="17" y="53" font-family="{FONT_MONO}" font-size="8" fill="{p["muted"]}">STATIC</text>
      <path d="M 56 41 H 76" stroke="{p["klein"]}" stroke-width="1.8" stroke-dasharray="4 4" class="wire"/>
      <text x="80" y="46" font-family="{FONT_MONO}" font-size="15" font-weight="900" fill="{p["vermilion"]}" class="blink">≠</text>
      <rect x="98" y="21" width="46" height="40" rx="5" fill="{p["surface"]}" stroke="{p["border"]}" stroke-dasharray="3 2" stroke-width="1.1"/>
      <text x="109" y="40" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{p["ink"]}">IDE</text>
      <text x="109" y="53" font-family="{FONT_MONO}" font-size="8" fill="{p["muted"]}">RUN</text>
    </g>'''
    if kind == "matrix":
        # Smooth mini density wave instead of static rectangles!
        return f'''
    <g transform="translate(876, 17)">
      <rect x="0" y="0" width="154" height="82" rx="8" fill="{p["recess"]}" stroke="{p["border"]}" stroke-width="1"/>
      <line x1="14" y1="66" x2="140" y2="66" stroke="{p["border"]}" stroke-width="1.2"/>
      <path d="M 14 65 C 34 64, 44 22, 64 22 C 84 22, 96 58, 140 65" fill="{p["klein"]}" fill-opacity="0.18" stroke="{p["klein"]}" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M 14 65 C 48 65, 68 16, 92 16 C 114 16, 124 54, 140 65" fill="{p["mint"]}" fill-opacity="0.22" stroke="{p["mint"]}" stroke-width="2.2" stroke-linecap="round" class="blink"/>
      <circle cx="92" cy="16" r="3" fill="{p["vermilion"]}" class="blink"/>
    </g>'''
    pages: list[str] = []
    for idx in range(3):
        px = 14 + idx * 45
        stroke = p["vermilion"] if idx == 2 else p["border"]
        pages.append(
            f'<rect x="{px}" y="12" width="36" height="58" rx="4" fill="{p["surface"]}" stroke="{stroke}" stroke-width="1.1"/>'
            f'<text x="{px + 6}" y="24" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{p["muted"]}">P{idx + 1}</text>'
        )
        if idx < 2:
            for l_i, lw in enumerate((22, 17, 23, 15)):
                ly = 33 + l_i * 8
                pages.append(
                    f'<line x1="{px + 6}" y1="{ly}" x2="{px + 6 + lw}" y2="{ly}" stroke="{p["ink2"]}" stroke-opacity="0.65" stroke-width="2" stroke-linecap="round"/>'
                )
        else:
            pages.append(
                f'<rect x="{px + 6}" y="31" width="24" height="9" rx="1.5" fill="{p["klein"]}"/>'
                f'<rect x="{px + 6}" y="43" width="17" height="9" rx="1.5" fill="{p["mint"]}"/>'
                f'<rect x="{px + 6}" y="55" width="24" height="9" rx="1.5" fill="{p["vermilion"]}"/>'
                f'<line x1="{px + 3}" y1="30" x2="{px + 33}" y2="30" stroke="{p["mint"]}" stroke-width="2" class="scan"/>'
            )
    return f'''
    <g transform="translate(876, 17)">
      <rect x="0" y="0" width="154" height="82" rx="8" fill="{p["recess"]}" stroke="{p["border"]}" stroke-width="1"/>
      {"".join(pages)}
    </g>'''


def build_cartridge(item: dict[str, str], z_matrix: list[list[float]], dark: bool) -> str:
    p = palette(dark)
    ak = item["accent_key"]
    accent = p[ak]
    accent_bg = p[f"{ak}_bg"]
    accent_ink = p[f"{ak}_ink"]

    slug = item["slug"]
    runtime = item["runtime"]
    pill_x = 108 + round(len(slug) * 11.2) + 16
    pill_w = round(len(runtime) * 6.9) + 20

    cta_fill = p["klein"] if ak == "klein" else p["key_bg"]
    cta_stroke = p["klein"] if ak == "klein" else accent
    cta_ink = "#FFFFFF" if ak == "klein" else accent_ink

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 116" width="1200" height="116" role="img" aria-label="{esc(slug)} — {esc(item['summary'])}">
  <style>
    @keyframes pulseOp {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.42; }} }}
    @keyframes wireDash {{ to {{ stroke-dashoffset: -16; }} }}
    @keyframes pageScan {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(34px); }} }}
    .blink {{ animation: pulseOp 2.8s ease-in-out infinite; }}
    .wire {{ animation: wireDash 1.4s linear infinite; }}
    .scan {{ animation: pageScan 2.6s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .blink, .wire, .scan {{ animation: none !important; }}
    }}
  </style>

  <rect x="1" y="1" width="1198" height="114" rx="11" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.4"/>

  <!-- Left Anodized Spine -->
  <rect x="1.5" y="14" width="5.5" height="88" rx="2.5" fill="{accent}"/>

  <!-- Slot Index Bay -->
  <text x="24" y="42" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{p["muted"]}" letter-spacing="1.4">QL-BAY</text>
  <text x="23" y="77" font-family="{FONT_MONO}" font-size="30" font-weight="900" fill="{accent}">{esc(item["slot"])}</text>
  <line x1="88" y1="18" x2="88" y2="98" stroke="{p["hairline"]}" stroke-width="1.2"/>

  <!-- Cartridge Title & Runtime Tag -->
  <text x="108" y="34" font-family="{FONT_MONO}" font-size="18.5" font-weight="800" fill="{p["ink"]}">{esc(slug)}</text>
  <rect x="{pill_x}" y="17" width="{pill_w}" height="22" rx="4.5" fill="{accent_bg}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>
  <text x="{pill_x + 10}" y="31.5" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{accent_ink}" letter-spacing="0.4">{esc(runtime)}</text>

  <!-- One-Line Capability & Boundary -->
  <text x="108" y="61" font-family="{FONT_SANS}" font-size="13.8" font-weight="600" fill="{p["ink2"]}">{esc(item["summary"])}</text>

  <!-- Recessed Command Strip -->
  <rect x="108" y="74" width="748" height="25" rx="5" fill="{p["recess"]}" stroke="{p["hairline"]}" stroke-width="1"/>
  <text x="119" y="90.5" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{accent}">$</text>
  <text x="133" y="90.5" font-family="{FONT_MONO}" font-size="11" font-weight="500" fill="{p["muted"]}">{esc(item["command"])}</text>

  <!-- Bespoke Animated Micro-Visualizer -->
  {build_mini_viz(item["viz"], z_matrix, p, dark)}

  <!-- Tactile Action Button -->
  <rect x="1048" y="37" width="132" height="42" rx="8" fill="{cta_fill}" stroke="{cta_stroke}" stroke-width="1.3"/>
  <text x="1114" y="62" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{cta_ink}" letter-spacing="0.5">{esc(item["cta"])}</text>
</svg>
'''


def build_open_slot(dark: bool) -> str:
    p = palette(dark)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 62" width="1200" height="62" role="img" aria-label="Open expansion bay for future skills, scripts, and prototypes">
  <style>
    @keyframes slotMarch {{ to {{ stroke-dashoffset: -20; }} }}
    @keyframes plusGlow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
    .march {{ animation: slotMarch 2.2s linear infinite; }}
    .plus {{ animation: plusGlow 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .march, .plus {{ animation: none !important; }}
    }}
  </style>
  <rect x="1.5" y="1.5" width="1197" height="59" rx="10" fill="{p["chassis"]}" stroke="{p["border"]}" stroke-width="1.3" stroke-dasharray="6 4" class="march"/>
  <circle cx="38" cy="31" r="13" fill="{p["klein_bg"]}" stroke="{p["klein"]}" stroke-opacity="0.55" stroke-width="1.1" class="plus"/>
  <path d="M 38 25 V 37 M 32 31 H 44" stroke="{p["klein_ink"]}" stroke-width="2" stroke-linecap="round" class="plus"/>
  <text x="64" y="35.5" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{p["ink"]}">QL-[N+1] // OPEN BAY</text>
  <text x="236" y="35.5" font-family="{FONT_SANS}" font-size="13" font-weight="500" fill="{p["muted"]}">新增 Skill、独立脚本或奇思原型？放入自包含子目录，在 CARTRIDGES 列表加一项即可压印新卡带</text>
  <text x="1174" y="35.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{p["klein_ink"]}">DROP-IN SPEC ↓</text>
</svg>
'''


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    PILLS_DIR.mkdir(parents=True, exist_ok=True)
    z_matrix = load_z_matrix()

    for dark in (False, True):
        suffix = "dark" if dark else "light"
        (MEDIA / f"masthead-{suffix}.svg").write_text(
            build_masthead(z_matrix, dark=dark), encoding="utf-8"
        )
        (PILLS_DIR / f"nav-cartridges-{suffix}.svg").write_text(
            build_keycap("CARTRIDGES ↓", "klein", 148, dark=dark), encoding="utf-8"
        )
        (PILLS_DIR / f"nav-live-{suffix}.svg").write_text(
            build_keycap("LIVE STAGE ↓", "mint", 148, dark=dark), encoding="utf-8"
        )
        (PILLS_DIR / f"nav-install-{suffix}.svg").write_text(
            build_keycap("QUICK INSTALL ↓", "vermilion", 168, dark=dark), encoding="utf-8"
        )
        (PILLS_DIR / f"nav-setup-{suffix}.svg").write_text(
            build_keycap("SETUP DOCS ↗", None, 134, dark=dark), encoding="utf-8"
        )
        for item in CARTRIDGES:
            slug = item["slug"]
            (CARDS_DIR / f"{slug}-{suffix}.svg").write_text(
                build_cartridge(item, z_matrix, dark=dark), encoding="utf-8"
            )
        (CARDS_DIR / f"slot-next-{suffix}.svg").write_text(
            build_open_slot(dark=dark), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
