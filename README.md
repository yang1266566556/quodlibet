<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/media/hero-light.svg" />
  <img src="docs/media/hero-light.svg" width="100%" alt="Quodlibet：个人 Agent 技能、科研工具与奇思造物工坊" />
</picture>

<p>
  <img src="https://img.shields.io/badge/Atelier-Quodlibet-0F766E?style=flat-square" alt="Atelier Quodlibet" />
  <img src="https://img.shields.io/badge/Standard-Agent_Skills_(SKILL.md)-1D4ED8?style=flat-square" alt="Agent Skills Standard" />
  <img src="https://img.shields.io/badge/Runtimes-Python_3_%7C_R_(ggplot2)_%7C_AnyLogic_8.9-334155?style=flat-square" alt="Runtimes" />
  <img src="https://img.shields.io/badge/Hosts-Codex_%7C_Claude_Code_%7C_Cursor_%7C_Antigravity-6D28D9?style=flat-square" alt="Compatible Hosts" />
</p>

<p>
  <a href="#货架总览">货架总览</a> ·
  <a href="#模块陈列架">模块陈列架</a> ·
  <a href="#安装与接入">安装与接入</a> ·
  <a href="#目录与扩容约定">目录与扩容约定</a> ·
  <a href="docs/skill-setup.md">环境配置手册</a>
</p>

</div>

---

# Quodlibet · 技能与奇思造物工坊

**Quodlibet**（拉丁语 *quod + libet*，意为**「兴之所至的一切 / 自由命题杂集」**）是一间持续生长的个人工具与脑洞陈列室，用来安放日常打磨沉淀的 **Agent Skills**、**确定性科研/工程脚本**，以及随时冒出来的**实验小原型**。

每件造物在各自目录内**自包含**，具备明确的输入、可复核的输出，以及「脚本能证明什么、不能代替什么」的诚实边界。**按手头问题单取一件即可，各模块互不构成串行流水线。**

---

## 货架总览

| 模块入口 | 货架分类 | 解决的核心问题与能力边界 | 运行环境 | 参考与核验 |
| :--- | :---: | :--- | :--- | :--- |
| **[`anylogic-native-modeling`](skills/anylogic-native-modeling/SKILL.md)** | `🧩 Skill` | 静态盘点 `.alp` 道路对象、车道引用与相对资源路径；**静态检查 ≠ 同版 IDE 构建运行验收** | Python 3 · AnyLogic 8.9 | [检查器边界](skills/anylogic-native-modeling/references/codex-tool-boundaries.md) · [验证指南](skills/anylogic-native-modeling/references/validation-guide.md) · [交接记录](skills/anylogic-native-modeling/CHANGELOG.md) |
| **[`r-academic-plots`](skills/r-academic-plots/SKILL.md)** | `🧩 Skill` | 零私人书库依赖生成论文级 `ggplot2` 图表，同步导出净图（`-clean`）与带解读说明图（`-annotated`） | R · `ggplot2` | [图型目录](skills/r-academic-plots/references/chart-catalog.md) · [样式约定](skills/r-academic-plots/references/style-guide.md) · [主题函数](skills/r-academic-plots/scripts/academic_plot_helpers.R) |
| **[`pdf-to-notes`](skills/pdf-to-notes/SKILL.md)** | `🧩 Skill` | 先按页探测文字层，再自动分流文本抽取、原页渲染、联系表与局部放大；**页面渲染不是 OCR** | Python 3 · PyMuPDF / Poppler | [常见坑位](skills/pdf-to-notes/references/pitfalls.md) · [链接检查](skills/pdf-to-notes/scripts/check_docs.py) · [冒烟测试](skills/pdf-to-notes/tests/smoke_test.py) |
| *`Slot [N + 1]`* | `🛠️ / 🧪` | *预留开放插槽：后续新增的 Agent Skill、独立 CLI 脚本或奇思原型在此一行入架* | 按模块独立声明 | [查看扩容约定](#目录与扩容约定) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/workshop-flow-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/media/workshop-flow-light.svg" />
  <img src="docs/media/workshop-flow-light.svg" width="100%" alt="Quodlibet 模块单件取用、探针门控与持续上架流程" />
</picture>

---

## 模块陈列架

### 🧩 Shelf 01 · Agent Skills（可独立挂载的工作流技能包）

#### 1. `anylogic-native-modeling` — 原生仿真模型静态审计与验收门控

拿到一个 AnyLogic 工程时，怎样区分「XML 没报错」与「模型真能跑通」？本模块提供只读 Python 检查脚本，用于在迁移或增量修改 `.alp` 前提取对象清单、校验内部引用与核对相对资源路径；脚本不会凭空生成模型，也不能替代同版本 AnyLogic IDE 的打开、构建、运行与重保存验收。

- **入口文档**：[SKILL.md](skills/anylogic-native-modeling/SKILL.md) · [工具能力边界](skills/anylogic-native-modeling/references/codex-tool-boundaries.md) · [分级验证指南](skills/anylogic-native-modeling/references/validation-guide.md) · [已知错误库](skills/anylogic-native-modeling/references/known-errors.md)

<details>
<summary><strong>⚡ 展开试跑：盘点 .alp 静态对象清单与运行检查器自测</strong></summary>

<br />

将下方 `model.alp` 替换为本地 `.alp` 工程路径即可输出结构化对象与引用报告（当前检查器仅针对 `.alp`，不据此推断 `.alpx` 或运行时交通流表现；公开可编辑的参考模型可参见 [complex-system-modeling/anylogic](https://github.com/yang1266566556/complex-system-modeling/tree/main/anylogic)）：

```sh
# 提取 .alp 静态对象清单、引用与可移植性检查
python skills/anylogic-native-modeling/scripts/inspect_model.py model.alp --json
python skills/anylogic-native-modeling/scripts/validate_references.py model.alp
python skills/anylogic-native-modeling/scripts/check_portability.py model.alp

# 无需本地 .alp 工程，直接运行内置检查器回归自测
python skills/anylogic-native-modeling/scripts/test_checkers.py
```

更多经过真机验证的门控记录见 [验证状态总表](skills/anylogic-native-modeling/references/verification-status.md) 与 [CHANGELOG.md](skills/anylogic-native-modeling/CHANGELOG.md)。

</details>

---

#### 2. `r-academic-plots` — 零私库依赖的出版级 R 学术绘图

把数据表映射为结构规范的科研图形，内置 `cassatt`、`hiroshige`、`rdbu`、`bluegreen`、`okabe-ito` 等学术调色板与主题辅助函数，默认同时输出保留坐标与图例的净图（`-clean`）以及带解读文字的说明图（`-annotated`）。即使未配置任何本地私人图书目录，也可直接用内置规则和合成数据复现完整出图。

- **入口文档**：[SKILL.md](skills/r-academic-plots/SKILL.md) · [图型目录](skills/r-academic-plots/references/chart-catalog.md) · [样式约定](skills/r-academic-plots/references/style-guide.md) · [绘图脚本](skills/r-academic-plots/scripts/render_heatmap_gallery.R) · [辅助函数](skills/r-academic-plots/scripts/academic_plot_helpers.R)

<details>
<summary><strong>🎨 展开试跑：用内置 6 × 5 合成 TSV 一键复现四配色学术热图（含实出图预览）</strong></summary>

<br />

<table>
  <tr>
    <th width="50%">Cassatt 单幅热图（按列 Z-score 标准化）</th>
    <th width="50%">同一份合成数据的四套学术配色画廊</th>
  </tr>
  <tr>
    <td align="center">
      <a href="docs/media/heatmap-cassatt.png">
        <img src="docs/media/heatmap-cassatt.png" width="100%" alt="六个合成样本、五项特征的 Cassatt 热图，图右标尺为 Z-score" />
      </a>
    </td>
    <td align="center">
      <a href="docs/media/heatmap-gallery.png">
        <img src="docs/media/heatmap-gallery.png" width="100%" alt="同一份合成数据在四种配色下的原始输出对比" />
      </a>
    </td>
  </tr>
  <tr>
    <td colspan="2"><sub>数据源于内置合成示例 <a href="skills/r-academic-plots/examples/heatmap_demo.tsv"><code>heatmap_demo.tsv</code></a>（6 个样本 × 5 项特征，非实测数据）：前三幅使用列标准分，Bluegreen 面板将最小标准分平移至零。</sub></td>
  </tr>
</table>

在仓库根目录执行（需本机装有 R 及 `ggplot2`、`readr`、`tidyr`、`dplyr`；另装 `patchwork` 时额外输出四图拼版）：

```sh
Rscript --vanilla skills/r-academic-plots/scripts/render_heatmap_gallery.R --output=output/heatmaps
```

</details>

---

#### 3. `pdf-to-notes` — 先探测文字层的可回查 PDF 笔记提取

读一份 PDF 时，怎样避免把「没有可抽取文字层的图形页/扫描页」误当成空白页？本模块强制**先按页探测（`probe`）**：文字充足的页面走文本抽取并严格保留页码锚点（`## pN`）；无文字层或关键图表页走原页渲染、多页联系表（`sheet`）与局部放大图（`zoom`），并配备纯标准库 Markdown 链接与锚点校验器。

- **入口文档**：[SKILL.md](skills/pdf-to-notes/SKILL.md) · [后端降级与常见坑位](skills/pdf-to-notes/references/pitfalls.md) · [PDF 工具脚本](skills/pdf-to-notes/scripts/pdf_tools.py) · [文档链接检查器](skills/pdf-to-notes/scripts/check_docs.py)

<details>
<summary><strong>📄 展开试跑：探测内置三页混合示例 PDF（2 页可选文字 + 1 页纯几何色块）</strong></summary>

<br />

仓库附带专为本工坊生成的三页合成示例 [field-notes.pdf](docs/media/field-notes.pdf)（由纯标准库脚本 [make_field_notes.py](docs/visual-sources/make_field_notes.py) 生成，不取自任何私人报告）：前两页含可选中英文文本，第三页仅有几何色块而无文字操作符。

首次使用可按 [requirements.txt](skills/pdf-to-notes/requirements.txt) 安装依赖，随后在**仓库根目录**执行：

```sh
python -m pip install -r skills/pdf-to-notes/requirements.txt

# 1. 先探测页数、文字层覆盖与当前可用后端（PyMuPDF → Poppler → workbuddy-pdf 自动降级）
python skills/pdf-to-notes/scripts/pdf_tools.py probe docs/media/field-notes.pdf

# 2. 抽取逐页正文并保留页码索引至 output/text/all.md
python skills/pdf-to-notes/scripts/pdf_tools.py text docs/media/field-notes.pdf output/text

# 3. 运行全套离线冒烟测试与文档本地链接校验
python skills/pdf-to-notes/tests/smoke_test.py
python skills/pdf-to-notes/scripts/check_docs.py README.md docs
```

预期探测结果：**共 3 页，其中 2 页含文字层、1 页无可抽取文字**；第三页的图形含义仍以原页渲染为准。

</details>

---

## 安装与接入

- **只想本地试跑脚本**：无需安装任何 Agent，克隆仓库后直接在根目录运行各模块抽屉中的命令即可。
- **想在项目或全局 Agent 中挂载**：每个技能目录均**自包含**——请复制所需的整个 `skills/<技能名>/` 文件夹（不要只复制单份 `SKILL.md`），放入目标宿主识别的技能目录（如 `.agents/skills/`、`.cursor/skills/` 或 `.claude/skills/`）。各宿主路径约定与 R 可选本地配置详见 [安装与环境配置手册](docs/skill-setup.md)。
- **使用 GitHub CLI 按名称安装**：若本机 `gh skill install --help` 可用，可按需挑单件安装（以下为分宿主备选示例，非串行步骤）：

```sh
gh skill install yang1266566556/quodlibet pdf-to-notes --agent codex --scope user
gh skill install yang1266566556/quodlibet r-academic-plots --agent cursor --scope user
gh skill install yang1266566556/quodlibet anylogic-native-modeling --agent claude-code --scope user
```

> [!NOTE]
> 技能目录自包含仅指指令、辅助脚本与公开合成示例齐备，不代表第三方运行时（如 R、Poppler、AnyLogic）或商业软件许可证随仓库分发；脚本亦不会替用户自动执行 `install.packages()`。

---

## 目录与扩容约定

```text
quodlibet/
├── README.md                          # 工坊货架总览、等权模块抽屉与通用接入指南
├── docs/
│   ├── skill-setup.md                 # 多 Agent 技能目录挂载、CLI 安装与可选本地环境配置
│   ├── media/                         # 明暗双主题自适应 SVG 图版、合成示例 PDF 与实出热图
│   └── visual-sources/                # 零外部依赖的 SVG 图版与合成 PDF 生成源码
└── skills/                            # Shelf 01 · 自包含 Agent Skills（每目录含 SKILL.md）
    ├── anylogic-native-modeling/      #   .alp 静态对象审计、引用核验与真机验收门控规范
    ├── r-academic-plots/              #   ggplot2 学术主题、调色板、合成 TSV 与双版本导出脚本
    └── pdf-to-notes/                  #   PDF 文字层探针、多后端降级抽取/渲染与 Markdown 链接检查
```

### 新增一件造物的最小约定（Slot `[N + 1]`）

为了让这间工坊在日后不断塞进新 Skill、小工具或古怪想法时依然干净有序，每次新增只需遵循三步：

1. **独立目录自包含落盘**：新的 Agent 技能放入 `skills/<name>/`（带 `SKILL.md`）；未来的独立脚本或实验小原型可按需归入 `tools/<name>/` 或 `lab/<name>/`，互不交叉引用未声明的机器路径。
2. **附带免私库验证入口**：提供一个基于公开合成样本或标准库的试跑/自测命令，并写明工具的能力边界。
3. **总表一行上架**：在[货架总览](#货架总览)登记一行，并在[模块陈列架](#模块陈列架)补一张同规格 `<details>` 试跑抽屉——顶部双主题封面与安装章节均无需改动。

<details>
<summary><strong>📐 视觉资产来源与仓库维护边界</strong></summary>

- **可复现视觉源码**：顶部双主题头图（`hero-light.svg` / `hero-dark.svg`）与流程示意图（`workshop-flow-light.svg` / `workshop-flow-dark.svg`）均由纯 Python 标准库脚本 [build_quodlibet_media.py](docs/visual-sources/build_quodlibet_media.py) 生成；头图右上矩阵直接读取内置合成数据 [heatmap_demo.tsv](skills/r-academic-plots/examples/heatmap_demo.tsv) 计算列标准分着色。三页测试文档由 [make_field_notes.py](docs/visual-sources/make_field_notes.py) 生成。
- **分发边界**：本仓库不收录私人图书源码、机器本地路径配置或课程原始报告；根目录当前未附开源许可证文件。

</details>
