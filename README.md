# Thomas-Latex-Trans

## English

Thomas-Latex-Trans is a Codex skill for rebuilding PDF, PPT, PPTX, DOC, and DOCX lecture materials into coherent Thomas-Tufte-style LaTeX book projects.

It is not an OCR-to-LaTeX transcription tool. Its purpose is textbook reconstruction: the agent should understand the educational content, reorganize it into a logical academic narrative, rewrite slide fragments into complete prose, rebuild mathematical expressions and tables, and use the semantic environments provided by the Thomas book template.

## 中文

Thomas-Latex-Trans 是一个用于 Codex 的 skill，目标是将 PDF、PPT、PPTX、DOC、DOCX 等课程讲义或课件重构为符合 Thomas-Tufte 风格的 LaTeX book 项目。

它不是 OCR 到 LaTeX 的逐字转写工具。它的核心任务是教材化重构：让模型理解材料中的知识内容，按照学术教材的逻辑重新组织章节，将幻灯片式碎片改写为完整论述，重建数学公式和表格，并充分使用 Thomas 模板提供的语义化环境。

## What It Does / 功能

- Creates a new Thomas-Tufte-style LaTeX book project, or appends later sources as new chapters.
- Scans source files in a stable order and records conversion metadata in `conversion_manifest.json`.
- Preserves auxiliary source extracts in `sources/*.source.md` for audit and revision.
- Creates chapter scaffolds under `chapters/NN_slug.tex`.
- Guides GPT-based visual interpretation for formulas, tables, charts, diagrams, and slide layouts.
- Enforces textbook-style reconstruction rather than slide-by-slide transcription.
- Validates generated chapters with a quality gate.

- 创建新的 Thomas-Tufte 风格 LaTeX book 项目，或将后续材料追加为新章节。
- 按稳定顺序扫描源文件，并在 `conversion_manifest.json` 中记录转换元数据。
- 将辅助提取文本保存在 `sources/*.source.md`，便于审阅和修订。
- 在 `chapters/NN_slug.tex` 下生成章节脚手架。
- 指导 GPT 对公式、表格、图表、示意图和幻灯片布局进行视觉理解。
- 强制执行教材化重构，而不是逐页或逐张幻灯片转写。
- 使用质量检查脚本校验生成章节。

## What It Does Not Do / 不做什么

- It does not treat OCR output as final prose.
- It does not copy slide text directly into chapters.
- It does not accept page-by-page or slide-by-slide structure as the final book structure.
- It does not flatten tables into plain paragraphs.
- It does not leave exercises without worked solutions.
- It does not keep presentation artifacts such as due dates, upload instructions, "Thank You", or "Questions?" slides.

- 不把 OCR 结果当作最终正文。
- 不直接复制幻灯片原文作为章节内容。
- 不接受逐页或逐张幻灯片结构作为最终书籍结构。
- 不把表格压平成普通段落。
- 不保留没有详解答案的习题。
- 不保留截止日期、提交说明、"Thank You"、"Questions?" 等展示性信息。

## Repository Layout / 仓库结构

```text
Thomas-Latex-Trans/
├── SKILL.md
├── references/
│   ├── book-project.md
│   ├── textbook-reconstruction.md
│   └── thomas-format.md
├── scripts/
│   ├── build_project.py
│   ├── convert_to_book.py
│   ├── quality_gate.py
│   └── scan_sources.py
├── examples/
│   ├── README.md
│   └── build_rebuilt_smi_books.py
├── README.md
├── INSTALL.md
├── LICENSE
├── requirements.txt
└── .gitignore
```

## Installation / 安装

Clone this repository into a Codex skill directory:

```bash
git clone https://github.com/Hatsuyuki017/Thomas-Latex-Trans.git ~/.agents/skills/Thomas-Latex-Trans
```

Or copy the repository directory into any Codex skill search path. The skill entry point is `SKILL.md`.

将本仓库克隆到 Codex skill 目录：

```bash
git clone https://github.com/Hatsuyuki017/Thomas-Latex-Trans.git ~/.agents/skills/Thomas-Latex-Trans
```

也可以将整个仓库目录复制到任意 Codex skill 搜索路径中。skill 的入口文件是 `SKILL.md`。

## Dependencies / 依赖

Required:

- Python 3.10+
- `pypdf`
- A local copy of the Thomas-Tufte bilingual book template, especially `Thomas-Tufte-bilingual-book.sty`

Recommended for compilation and validation:

- TeX Live or MacTeX
- `latexmk`
- XeLaTeX

Optional extraction tools:

- Marker (`marker_single`) for richer PDF/PPT/DOC extraction
- PDF rendering or multimodal inspection workflows for visual formula and table reconstruction

必需依赖：

- Python 3.10+
- `pypdf`
- Thomas-Tufte bilingual book template 的本地副本，尤其是 `Thomas-Tufte-bilingual-book.sty`

推荐用于编译和验证：

- TeX Live 或 MacTeX
- `latexmk`
- XeLaTeX

可选提取工具：

- Marker（`marker_single`），用于更丰富的 PDF/PPT/DOC 内容提取
- PDF 渲染或多模态检查流程，用于视觉公式识别和表格重建

## Basic Workflow / 基本流程

Create a scaffold book project from one source file or a directory:

```bash
python scripts/convert_to_book.py /path/to/source-or-directory \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --title "Book Title" \
  --author "Author" \
  --publisher "Publisher" \
  --date "Date"
```

Append a later source file:

```bash
python scripts/convert_to_book.py /path/to/new.pdf \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --append
```

Then rewrite each generated placeholder chapter using GPT visual understanding and the rules in:

- `references/textbook-reconstruction.md`
- `references/thomas-format.md`
- `references/book-project.md`

Validate the final chapters:

```bash
python scripts/quality_gate.py /path/to/output-book
```

Compile the book:

```bash
cd /path/to/output-book
latexmk -xelatex main.tex
```

从一个源文件或目录创建书籍项目脚手架：

```bash
python scripts/convert_to_book.py /path/to/source-or-directory \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --title "Book Title" \
  --author "Author" \
  --publisher "Publisher" \
  --date "Date"
```

追加后续源文件：

```bash
python scripts/convert_to_book.py /path/to/new.pdf \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese \
  --append
```

随后根据以下规则文件，结合 GPT 的视觉理解能力，重写每一个占位章节：

- `references/textbook-reconstruction.md`
- `references/thomas-format.md`
- `references/book-project.md`

校验最终章节：

```bash
python scripts/quality_gate.py /path/to/output-book
```

编译书籍：

```bash
cd /path/to/output-book
latexmk -xelatex main.tex
```

## Reconstruction Standard / 重构标准

A finished chapter should read like a professionally authored university textbook chapter or lecture note. It should:

- organize content by concepts, results, examples, and applications rather than by slide pages;
- introduce notation before using it;
- rewrite bullet points into connected academic prose;
- use semantic environments such as `De`, `The`, `Pro`, `Le`, `Co`, `Exa`, `Rmk`, `Proof`, and `Sol` where appropriate;
- reconstruct formulas manually in valid LaTeX;
- reconstruct tables as `table` plus `tabular`, preferably with `booktabs`;
- convert assignments, quizzes, and tutorial questions into worked examples with complete solutions;
- remove presentation-only artifacts and administrative metadata.

最终章节应当读起来像专业撰写的大学教材章节或课程讲义。它应当：

- 按概念、结论、例题和应用组织内容，而不是按幻灯片页码组织；
- 先介绍符号，再使用符号；
- 将要点式文字改写为连贯的学术论述；
- 在适当位置使用 `De`、`The`、`Pro`、`Le`、`Co`、`Exa`、`Rmk`、`Proof`、`Sol` 等语义化环境；
- 用合法且规范的 LaTeX 手动重建公式；
- 将表格重建为 `table` 与 `tabular` 结构，优先使用 `booktabs` 风格；
- 将作业、测验和 tutorial questions 转化为带完整解答的 worked examples；
- 移除仅用于展示或行政说明的信息。

## Example / 示例

`examples/build_rebuilt_smi_books.py` is a course-specific example for generating a Statistical Modelling and Inference book from a local set of course PDFs. It is included as a pattern for real course projects, not as a universal one-click converter.

`examples/build_rebuilt_smi_books.py` 是一个课程特定示例，用于从本地课程 PDF 生成 Statistical Modelling and Inference 书籍项目。它展示真实课程项目的组织方式，但不是通用的一键转换器。

