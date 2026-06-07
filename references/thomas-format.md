# Thomas Chapter Format

Reconstruct source material into a Thomas-Latex-Book chapter, not a standalone article and not a slide transcript.

The final chapter must read like an authored textbook chapter. Preserve mathematical meaning, data, assumptions, examples, and the teaching sequence, but rewrite fragmented source material into complete academic prose.

## Hard Constraints

- Chapter files must not contain `\documentclass`, `\usepackage`, `\geometry`, `\title`, `\author`, `\date`, `\begin{document}`, or `\end{document}`.
- Start each source-derived file with `\chapter{...}`.
- Use `\section`, `\subsection`, and `\subsubsection` for knowledge navigation.
- Do not redefine theorem environments or load packages in chapter files.
- Preserve the original mathematical claims, formulas, examples, and proof order.
- Keep `sources/*.source.md` as the faithful, minimally edited extraction of the original document. Do not use this file for pedagogical rewriting.
- Put the pedagogically improved, book-style version in `chapters/*.tex`.
- Never accept page-by-page or slide-by-slide headings as the final structure.
- Never accept OCR text as final prose when it is fragmented, malformed, or slide-like.

## Environment Mapping

Use existing template environments:

| Source semantics | Thomas environment |
| --- | --- |
| definition | `De` |
| theorem | `The` |
| lemma | `Le` |
| corollary | `Co` |
| proposition / claim | `Pro` |
| example / worked example | `Exa` |
| remark / note | `Rmk` |
| proof | `Proof` |
| solution / answer / worked answer | `Sol` |

If a different Thomas template branch defines lowercase environments such as `definition`, `theorem`, `example`, `solution`, use that branch's native names. For the bundled Thomas-Tufte bilingual template, use `De`, `The`, `Pro`, `Exa`, `Proof`, and `Sol`.

The theorem-like environments take two arguments:

```latex
\begin{De}{Title}{label}
...
\end{De}
```

Use empty arguments when there is no real title or stable label:

```latex
\begin{The}{}{}
...
\end{The}
```

Only create semantic labels when the item is referenced, already labeled, or likely to be reused.

## Slide-to-Book Restructuring

- Do not mechanically create one `\section{Slide N: ...}` per slide.
- Use slide titles as hints for section/subsection structure.
- Merge slide fragments into coherent sections organized by concept, method, theorem, or worked example.
- Introduce notation and assumptions before using them.
- Add explanatory transitions between related topics.
- Rewrite bullets into paragraphs unless they are genuinely parallel conditions, algorithm steps, or checklist items.
- Remove obvious presentation-only text such as standalone "Outline", repeated course title footers, duplicated slide headings, navigation pages, and closing slides.
- Convert genuinely consecutive bullet fragments into a single `itemize` or `enumerate`, not multiple one-item lists.
- Convert formulas into `\[...\]`, `equation`, or `align*` as appropriate.

## Source Fidelity and Pedagogical Improvement

If the source PDF/PPT/DOC is not written with book-style logic or prose:

- First produce `sources/NN_slug.source.md` as a faithful Markdown extraction of the original content, order, formulas, examples, and exercise statements.
- Then write `chapters/NN_slug.tex` as a polished Thomas-Latex-Book chapter.
- The LaTeX chapter may improve transitions, terminology, notation setup, and section logic, but must not silently change mathematical claims or problem data.
- If the final chapter adds explanatory material beyond the source, keep it consistent with the course topic and make it serve clarity rather than adding unrelated theory.

When a concept is unclear or underspecified:

- Restate the concept with complete notation and assumptions.
- Explain the role of the concept in the chapter before using it in formulas or examples.
- Separate definition, intuition, and consequences when that improves readability.
- Use `De`, `The`, `Pro`, or `Rmk` environments when the source semantics support them.

When an example or exercise solution is too brief:

- Preserve the original problem statement.
- Add a complete solution in `Sol`, including the setup, substitutions, algebraic or probabilistic reasoning, and final conclusion.
- Do not skip routine but necessary transformations if they are needed for a student to follow the answer.
- State any distributional facts, estimators, or test statistics used in the solution before applying them.

## Tables

Reconstruct every source table as a table. Do not flatten tables into paragraphs or bullet lists.

Use professional LaTeX:

```latex
\begin{table}[H]
\centering
\caption{Descriptive caption}
\begin{tabular}{lll}
\toprule
Column A & Column B & Column C \\
\midrule
... & ... & ... \\
\bottomrule
\end{tabular}
\end{table}
```

Use `booktabs` commands already provided by the template. Align numeric columns consistently. Add captions that describe the table's educational role. Add labels only when the table is referenced.

## Exercises, Assignments, and Solutions

Assignments, quizzes, tutorial questions, exercises, and practice problems must be converted into worked textbook examples.

Remove administrative metadata:

- assignment numbers when they are only administrative;
- due dates;
- upload or submission instructions;
- platform names;
- contact details;
- marks allocation unless needed to understand multi-part weighting.

Retain the actual mathematical/statistical question and convert it to:

```latex
\begin{Exa}{Descriptive title}{}
...
\end{Exa}

\begin{Sol}
...
\end{Sol}
```

Every exercise-like item must have a complete solution. Show setup, formulas, substitutions, calculations, decision rules, and final interpretation.

## Mathematical Expressions

Rebuild formulas; do not trust OCR.

- Use `$...$` for inline math.
- Use `equation`, `align`, `align*`, or `\[...\]` for display math.
- Correct broken subscripts, superscripts, brackets, hats, bars, Greek letters, and distribution notation.
- Standardize notation across the chapter.
- Verify formulas are mathematically consistent with surrounding prose and examples.
- Prefer readable derivations over long unstructured formula lines.

## Presentation Artifacts

Remove non-instructional presentation content entirely, including:

- "Thank You", "谢谢", "Questions?", "Any Questions?";
- "End of Lecture", summary-only closing slides, contact information slides;
- duplicated course title footers and page navigation text;
- upload instructions, due dates, and administrative assignment instructions.

These strings must not appear in final chapter files.

## Minimal Quality Bar

Before accepting a chapter:

- It has one clear `\chapter`.
- It has no preamble.
- It does not use raw slide numbers as the main structure unless slide number is academically meaningful.
- Lists are not split into many single-item list environments.
- Mathematical environment arguments are syntactically complete.
- Faithful extracted source Markdown exists when the original was not already clean book prose.
- Improved explanations and completed solutions are in the LaTeX chapter, not mixed into the faithful source Markdown.
- No `\section{Page ...}`, `\subsection{Page ...}`, `Slide ...`, or similar source-layout structure remains.
- Every detected exercise-like item is represented as `Exa` plus `Sol`.
- Tables are represented as LaTeX tables.
- Formula-heavy sections compile and are readable as textbook mathematics.
