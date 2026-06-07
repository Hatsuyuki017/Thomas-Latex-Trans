# Textbook Reconstruction Rules

Use this reference when the source is a PDF/PPT/PPTX slide deck, scanned handout, worksheet, assignment, or OCR-heavy document.

## Priority Order

1. GPT visual understanding of pages/slides, formulas, diagrams, charts, and tables.
2. Structural reasoning about the intended course sequence.
3. OCR or Marker text as auxiliary evidence.

Never let OCR ordering, page breaks, or slide layout determine the final chapter structure.

## Chapter Authoring Process

For each source file:

1. Inspect page/slide images directly when formulas, tables, charts, diagrams, or layout carry meaning.
2. Build a content outline by topic: definitions, assumptions, results, methods, examples, exercises, proofs, and applications.
3. Choose a chapter title and section titles that describe the academic topic, not the original file/page/slide.
4. Write a coherent exposition:
   - introduce concepts before using them;
   - define notation explicitly;
   - connect sections with explanatory transitions;
   - convert bullet fragments into complete prose;
   - use lists only for genuine parallel conditions or stepwise procedures.
5. Classify semantic content into Thomas environments:
   - `De` for concepts and notation;
   - `The`, `Pro`, `Le`, `Co` for formal results;
   - `Exa` for examples, exercises, and problems;
   - `Proof` for derivations of formal results;
   - `Sol` for worked answers;
   - `Rmk` for interpretation, caveats, and practical notes.
6. Rebuild mathematics manually in LaTeX and verify consistency.
7. Rebuild every source table as a LaTeX table.
8. Remove presentation artifacts and administrative material.
9. Run the quality gate and compile.

## Writing Standard

The final prose should resemble university lecture notes or a textbook chapter. It should not preserve slide phrasing unless the original wording is a formal mathematical statement or exact problem data.

Good output:

- has paragraphs with topic sentences;
- explains why a definition or result matters;
- states assumptions before conclusions;
- gives complete calculations in examples;
- uses captions and labels only when helpful.

Bad output:

- `\section{Page 1}`;
- copied bullet fragments;
- repeated source headings;
- plain-text tables;
- assignment due dates;
- missing exercise solutions;
- formulas copied from OCR without correction.

## Exercise Conversion

For any heading or text such as "Assignment", "Quiz", "Tutorial Question", "Exercise", "Practice Problem", or similar:

1. Remove due dates, submission instructions, and administrative text.
2. Preserve the mathematical problem statement.
3. Convert the problem into `Exa`.
4. Add a complete `Sol`.
5. Show all essential algebra, probability/statistical reasoning, test statistic construction, confidence interval calculation, proof steps, and final interpretation.

No exercise-like item may remain without a solution.

## Table Reconstruction

When a source page visually contains rows and columns, reconstruct it as a table even if OCR output is linear text.

Use:

- `\begin{table}[H]` if the project style permits fixed placement;
- `\centering`;
- a short descriptive `\caption{...}`;
- `tabular` with aligned columns;
- `\toprule`, `\midrule`, `\bottomrule`.

Do not use screenshots of tables unless the table is impossible to reconstruct and the user explicitly accepts an image fallback.

## Formula Reconstruction

Treat formulas as mathematical content, not typography.

Common OCR repairs:

- hats and bars on estimators;
- Greek letters and distribution parameters;
- subscripts such as $X_i$, $S^2$, $\hat{\theta}$;
- quantiles such as $z_{\alpha/2}$ and $t_{n-1,\alpha/2}$;
- matrix transposes and inverses;
- summation limits and products;
- brackets in likelihoods and confidence intervals.

Use `align*` for multi-step derivations and make each equality or implication meaningful.

## Final Acceptance Checklist

A final chapter is acceptable only if:

- it has one `\chapter`;
- it has logical academic sections;
- it contains no page/slide scaffolding;
- it uses semantic environments for definitions, results, examples, proofs, and solutions;
- every exercise-like item has a solution;
- tables are real LaTeX tables;
- formula notation is standardized and compiles;
- no presentation artifact remains.
