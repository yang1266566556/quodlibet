<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/masthead-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/media/masthead-light.svg" />
  <img src="docs/media/masthead-light.svg" width="100%" alt="QUODLIBET — Modular rack for agent skills, research scripts, and experimental contraptions" />
</picture>

<p>
  <a href="#live-stage"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/pills/nav-live-dark.svg" /><img src="docs/media/pills/nav-live-light.svg" height="32" alt="Live Stage" /></picture></a>&nbsp;
  <a href="#cartridges"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/pills/nav-cartridges-dark.svg" /><img src="docs/media/pills/nav-cartridges-light.svg" height="32" alt="Cartridges" /></picture></a>&nbsp;
  <a href="#quick-install"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/pills/nav-install-dark.svg" /><img src="docs/media/pills/nav-install-light.svg" height="32" alt="Quick Install" /></picture></a>&nbsp;
  <a href="docs/skill-setup.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/pills/nav-setup-dark.svg" /><img src="docs/media/pills/nav-setup-light.svg" height="32" alt="Setup Docs" /></picture></a>
</p>

</div>

<img src="docs/media/atelier-illustration.png" align="right" width="256" alt="Quodlibet modular workbench illustration" />

**Quodlibet**（拉丁语 *quod + libet*，「兴之所至的一切」）是一间持续生长的个人工具与脑洞工坊，用来收纳平时随手打磨出来的 **Agent Skills**、**确定性科研脚本**与**奇思小原型**。

- **单件自包含**：每张卡带在独立子目录内**自包含**，按手头问题单取一件即可，互不捆绑成笨重流水线。
- **探针与边界先行**：先跑只读探针再动手，明确区分「脚本静态证据」与「真机 / 原页事实」。
- **自由插拔扩容**：随时有新点子都能压印成一张新卡带直接入架。

<details>
<summary><b>🤖 What is this, a README for agents?</b> &nbsp;<sub>Claude Code · Codex · Cursor · Antigravity — expand routing manifest</sub></summary>

<br />

If your human pointed you at this repository, **do not load every folder into context**. Match the active task to the single narrowest cartridge below, read its `SKILL.md` first, and respect its verification gate:

- **`.alp` / AnyLogic Road Traffic XML** → [`skills/anylogic-native-modeling/SKILL.md`](skills/anylogic-native-modeling/SKILL.md) · [tool boundaries](skills/anylogic-native-modeling/references/codex-tool-boundaries.md) · [validation guide](skills/anylogic-native-modeling/references/validation-guide.md) · [CHANGELOG](skills/anylogic-native-modeling/CHANGELOG.md)<br />
  Run `scripts/inspect_model.py`, `scripts/validate_references.py`, and `scripts/check_portability.py` read-only before touching a copy. Never claim a static pass equals a same-version AnyLogic IDE open, build, or simulation run.
- **R / `ggplot2` scientific chart or heatmap** → [`skills/r-academic-plots/SKILL.md`](skills/r-academic-plots/SKILL.md) · [style guide](skills/r-academic-plots/references/style-guide.md) · [chart catalog](skills/r-academic-plots/references/chart-catalog.md) · [helpers](skills/r-academic-plots/scripts/academic_plot_helpers.R)<br />
  Works standalone with zero private book directories configured. Export both `-clean` and `-annotated` figures (vector PDF/SVG + 300–600 dpi PNG); never run `install.packages()` on the user's machine.
- **PDF extraction / lecture notes / mixed scan + text** → [`skills/pdf-to-notes/SKILL.md`](skills/pdf-to-notes/SKILL.md) · [pitfalls](skills/pdf-to-notes/references/pitfalls.md) · [pdf_tools.py](skills/pdf-to-notes/scripts/pdf_tools.py) · [check_docs.py](skills/pdf-to-notes/scripts/check_docs.py)<br />
  **Always run `probe` before rendering.** Keep `## pN` page anchors in extracted text, render graphics-only pages (`render` / `sheet` / `zoom`) without pretending rendering is OCR, and validate Markdown links with `check_docs.py`.

To mount a skill permanently in a workspace, copy the entire `skills/<name>/` folder (never `SKILL.md` alone) into `.agents/skills/`, `.cursor/skills/`, or `.claude/skills/`. Full host matrix: [`docs/skill-setup.md`](docs/skill-setup.md).

</details>

<br clear="right" />

## Live Stage

<p align="center">
  <img src="docs/media/quodlibet-live.gif" width="100%" alt="Quodlibet Live Cartridge Stage — animated walkthrough of PDF page probing, R scientific plotting, and AnyLogic static auditing" />
</p>

<p align="center">
  <sub>实况舞台轮播三张卡带的工作流与边界门控 · 内置可复现测试件：<a href="docs/media/field-notes.pdf"><code>field-notes.pdf</code></a>（2 页可选文字 + 1 页纯几何图形，由 <a href="docs/visual-sources/make_field_notes.py"><code>make_field_notes.py</code></a> 生成）、<a href="skills/r-academic-plots/examples/heatmap_demo.tsv"><code>heatmap_demo.tsv</code></a>（附 <a href="docs/media/heatmap-gallery.png">四配色原始输出对照</a>）与公开可编辑路网 <a href="https://github.com/yang1266566556/complex-system-modeling/tree/main/anylogic"><code>complex-system-modeling/anylogic</code></a>。</sub>
</p>

## Cartridges

<p align="center">
  <a href="skills/anylogic-native-modeling/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/media/cards/anylogic-native-modeling-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="docs/media/cards/anylogic-native-modeling-light.svg" />
      <img src="docs/media/cards/anylogic-native-modeling-light.svg" width="100%" alt="QL-01 anylogic-native-modeling" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="skills/r-academic-plots/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/media/cards/r-academic-plots-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="docs/media/cards/r-academic-plots-light.svg" />
      <img src="docs/media/cards/r-academic-plots-light.svg" width="100%" alt="QL-02 r-academic-plots" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="skills/pdf-to-notes/SKILL.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/media/cards/pdf-to-notes-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="docs/media/cards/pdf-to-notes-light.svg" />
      <img src="docs/media/cards/pdf-to-notes-light.svg" width="100%" alt="QL-03 pdf-to-notes" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="#drop-in-spec">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/media/cards/slot-next-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="docs/media/cards/slot-next-light.svg" />
      <img src="docs/media/cards/slot-next-light.svg" width="100%" alt="QL-[N+1] Open Expansion Bay" />
    </picture>
  </a>
</p>

## Quick Install

**1. 免 Agent 本地直跑验证**（在仓库根目录按需挑一条执行）：

```sh
# 探测并抽取内置 3 页混合 PDF（首次使用可先 python -m pip install -r skills/pdf-to-notes/requirements.txt）
python skills/pdf-to-notes/scripts/pdf_tools.py probe docs/media/field-notes.pdf
python skills/pdf-to-notes/scripts/pdf_tools.py text docs/media/field-notes.pdf output/text

# 复现学术配色画廊（需本机 R + ggplot2 / readr / tidyr / dplyr；装有 patchwork 时额外生成四联拼版）
Rscript --vanilla skills/r-academic-plots/scripts/render_heatmap_gallery.R --output=output/heatmaps

# 静态盘点本地 AnyLogic .alp 工程对象清单（仅限 .alp 静态审计，不针对 .alpx）
python skills/anylogic-native-modeling/scripts/inspect_model.py model.alp --json

# 离线冒烟与全仓链接自检
python skills/pdf-to-notes/tests/smoke_test.py
python skills/pdf-to-notes/scripts/check_docs.py README.md docs skills
```

**2. 装入你的 Coding Agent**（复制整个自包含 `skills/<名称>/` 目录至 `.agents/skills/`、`.cursor/skills/` 或 `.claude/skills/`，或用支持 `gh skill install` 的 GitHub CLI 单件安装）：

```sh
gh skill install yang1266566556/quodlibet pdf-to-notes --agent codex --scope user
gh skill install yang1266566556/quodlibet r-academic-plots --agent cursor --scope user
gh skill install yang1266566556/quodlibet anylogic-native-modeling --agent claude-code --scope user
```

完整宿主路径、后端降级顺序与 R 可选配置见 **[`docs/skill-setup.md`](docs/skill-setup.md)**。技能目录自包含仅涵盖指令、脚本与公开合成样本，不包含第三方运行时或商业软件授权。

## Drop-in Spec

往架子上塞新造物只需三步，无需改动顶部报头或整体版式：

1. **自包含落盘**：Agent 技能放入 `skills/<slug>/`（含 `SKILL.md`），独立脚本或野生实验原型可放入 `tools/<slug>/` 或 `lab/<slug>/`，不硬编码本机私人路径。
2. **压印新卡带**：在 [`docs/visual-sources/build_quodlibet_media.py`](docs/visual-sources/build_quodlibet_media.py) 的 `CARTRIDGES` 列表中追加一项，运行 `python docs/visual-sources/build_quodlibet_media.py` 自动生成带微动效的明暗双色 SVG 卡带。
3. **挂上超链接**：在上方 [Cartridges](#cartridges) 区复制一段 `<a href="..."><picture>...</picture></a>` 指向新入口即可（实况动图亦可由 [`build_live_gif.ps1`](docs/visual-sources/build_live_gif.ps1) 一键重制）。
