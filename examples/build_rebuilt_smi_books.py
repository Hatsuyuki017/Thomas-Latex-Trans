#!/usr/bin/env python3
"""Build rebuilt SMI textbook and worked-problems Thomas book projects."""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "marker-Thomas-latex/Thomas-Latex-Book/Thomas-Book-Template/Chinese"
STYLE_SRC = ROOT / "marker-Thomas-latex/Thomas-Latex-Book/Thomas-Tufte-bilingual-book.sty"
BIB_SRC = ROOT / "marker-Thomas-latex/Thomas-Latex-Book/sample-handout.bib"

PDF_ORDER = [
    ("Introduction & Week 1.pdf", "Introduction and Statistical Inference"),
    ("SM&I Week 1, L2 and W2, L1.pdf", "Inference for a Population Mean"),
    ("SM&I Week 1, Lecture 2.pdf", "Hypothesis Testing and Power"),
    ("SM&I Week 2, Lecture 2.pdf", "Independent Two-Sample Inference"),
    ("SM&I Week 2, Lecture 2(1).pdf", "Paired Designs and Mean Differences"),
    ("Week 3, Lecture 2.pdf", "Inference for One Proportion"),
    ("Week 3, Lecture 2(1).pdf", "Comparing Two Proportions"),
    ("Week 4, lecture 2.pdf", "Computing for Statistical Modelling in R"),
    ("Week 5, Lecture 1.pdf", "Simple Linear Regression"),
    ("Week 5, Lecture 2(1).pdf", "Multiple Linear Regression"),
    ("Week 6.pdf", "Polynomial Regression and Model Comparison"),
    ("Week 9(1).pdf", "Least-Squares Estimators and Residuals"),
    ("Week 10.pdf", "One-Way Analysis of Variance"),
    ("Week 11.pdf", "Two-Way Analysis of Variance"),
    ("Week 12.pdf", "Maximum Likelihood Estimation"),
    ("Week 13&14.pdf", "Fisher Information and Likelihood Examples"),
]


def slugify(text: str) -> str:
    text = re.sub(r"[^A-Za-z0-9]+", "_", text)
    return re.sub(r"_+", "_", text).strip("_")


def unique_dir(base: Path) -> Path:
    if not base.exists():
        return base
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return base.with_name(f"{base.name}-{stamp}")


def patch_style_fonts(style_path: Path) -> None:
    text = style_path.read_text(encoding="utf-8")
    font_block = (
        "\\newcommand{\\book@setcjkfonts}{%\n"
        "  \\setCJKmainfont[AutoFakeBold=2,AutoFakeSlant=0.2]{Songti SC}%\n"
        "  \\setCJKsansfont[AutoFakeBold=2]{Songti SC}%\n"
        "  \\setCJKmonofont{Courier New}%\n"
        "  \\setCJKfamilyfont{bookkai}{Songti SC}%\n"
        "  \\def\\book@hasKai{1}%\n"
        "}\n\n"
    )
    text = re.sub(
        r"\\newcommand\{\\book@setcjkfonts\}\{.*?\\newcommand\{\\book@applynames\}",
        lambda _match: font_block + "\\newcommand{\\book@applynames}",
        text,
        flags=re.DOTALL,
    )
    style_path.write_text(text, encoding="utf-8")


def prepare_project(base_name: str) -> Path:
    project = unique_dir(ROOT / base_name)
    project.mkdir()
    for name in ("chapters", "sources", "assets"):
        (project / name).mkdir()
    shutil.copy2(STYLE_SRC, project / "Thomas-Tufte-bilingual-book.sty")
    patch_style_fonts(project / "Thomas-Tufte-bilingual-book.sty")
    if BIB_SRC.exists():
        shutil.copy2(BIB_SRC, project / "sample-handout.bib")
    return project


def extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    chunks = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        chunks.append(f"## Source page {i}\n\n{text.strip()}")
    return "\n\n".join(chunks)


def write_main(project: Path, metadata: dict[str, str], chapters: list[dict[str, str]]) -> None:
    inputs = "\n".join(
        f"% {item['index']:02d}: {item['source_name']}\n\\input{{{item['chapter_input']}}}\n"
        for item in chapters
    )
    main = rf"""% Auto-generated Thomas-Latex-Book entry point.
% Compile with XeLaTeX: latexmk -xelatex main.tex
\documentclass[nofonts,nohyper,nobib]{{tufte-book}}

\newcommand{{\BookLanguage}}{{chinese}}

\usepackage{{Thomas-Tufte-bilingual-book}}
\SetBookFontScheme{{tufte}}
\SetBookLanguage{{\BookLanguage}}
\OUCSetPalette{{0}}

\title{{{metadata['title']}}}
\date{{{metadata['date']}}}
\author{{{metadata['author']}}}
\publisher{{{metadata['publisher']}}}

\begin{{document}}

\frontmatter
\maketitle
\tableofcontents

\mainmatter

\part{{{metadata['part']}}}
{inputs}
\backmatter

\printindex

\end{{document}}
"""
    (project / "main.tex").write_text(main, encoding="utf-8")


FULL_CHAPTERS = [
    r"""\chapter{Introduction and Statistical Inference}

\section{From Data to Inference}

Statistical modelling begins with a distinction between the population we wish to understand and the sample we are able to observe. A population parameter is a fixed but usually unknown numerical feature of the population. A statistic is a quantity computed from the sample. The central task of inference is to use the observed statistic to make a defensible statement about the unknown parameter.

\begin{De}{Parameter and statistic}{}
A parameter is a numerical characteristic of a population distribution, such as a mean $\mu$, variance $\sigma^2$, or proportion $p$. A statistic is a numerical function of the sample, such as $\bar X$, $S^2$, or $\hat p$.
\end{De}

\begin{Rmk}{Sampling variation}{}
Different random samples from the same population generally produce different statistics. Inference is possible because probability models describe this sampling variation.
\end{Rmk}

\section{Estimators and Their Quality}

An estimator is a rule, not a single number. Once the sample has been observed, the estimator produces an estimate. Good estimators are judged by their repeated-sampling behaviour.

\begin{De}{Bias and mean squared error}{}
Let $\hat\theta$ estimate a parameter $\theta$. Its bias and mean squared error are
\[
\operatorname{Bias}(\hat\theta)=E(\hat\theta)-\theta,
\qquad
\operatorname{MSE}(\hat\theta)=E\{(\hat\theta-\theta)^2\}.
\]
The estimator is unbiased when $E(\hat\theta)=\theta$.
\end{De}

\begin{Pro}{Bias-variance decomposition}{}
For any estimator $\hat\theta$ with finite variance,
\[
\operatorname{MSE}(\hat\theta)=\operatorname{Var}(\hat\theta)+\operatorname{Bias}(\hat\theta)^2.
\]
\end{Pro}

\begin{Proof}
Write $\hat\theta-\theta=(\hat\theta-E\hat\theta)+(E\hat\theta-\theta)$. Squaring and taking expectations gives
\[
E\{(\hat\theta-\theta)^2\}
=E\{(\hat\theta-E\hat\theta)^2\}
+2(E\hat\theta-\theta)E(\hat\theta-E\hat\theta)
+(E\hat\theta-\theta)^2.
\]
The middle term is zero, which proves the result.
\end{Proof}

\begin{Exa}{Removing linear bias}{}
Suppose an estimator satisfies $E(\hat\theta)=a+b\theta$, where $b\ne 0$. Construct an unbiased estimator of $\theta$.
\end{Exa}

\begin{Sol}
We need a transformation whose expectation is $\theta$. Define
\[
\hat\theta^{\,*}=\frac{\hat\theta-a}{b}.
\]
Then
\[
E(\hat\theta^{\,*})=\frac{E(\hat\theta)-a}{b}
=\frac{a+b\theta-a}{b}=\theta.
\]
Thus $\hat\theta^{\,*}$ is unbiased.
\end{Sol}
""",
    r"""\chapter{Inference for a Population Mean}

\section{Sampling Distribution of the Sample Mean}

The sample mean summarizes the location of a quantitative population. If $X_1,\ldots,X_n$ are independent observations with mean $\mu$ and variance $\sigma^2$, then
\[
E(\bar X)=\mu,\qquad \operatorname{Var}(\bar X)=\frac{\sigma^2}{n}.
\]
When the population is normal, or when $n$ is large enough for the central limit theorem to be effective, this sampling distribution becomes the basis for confidence intervals and tests.

\begin{De}{Standard error}{}
The standard error of an estimator is the standard deviation of its sampling distribution. For the sample mean, the estimated standard error is $S/\sqrt n$.
\end{De}

\section{Confidence Intervals}

A confidence interval is a random interval constructed from the sample. Its confidence coefficient describes the long-run proportion of intervals that contain the true parameter.

\begin{The}{One-sample t interval}{}
If $X_1,\ldots,X_n$ are sampled from a normal population with unknown variance, then a $(1-\alpha)100\%$ confidence interval for $\mu$ is
\[
\bar X\pm t_{n-1,\alpha/2}\frac{S}{\sqrt n}.
\]
\end{The}

\begin{Exa}{Mean reading time}{}
A sample of $n=9$ students has mean reading time $\bar x=7.8$ seconds and sample standard deviation $s=1.0$ second. Construct a $95\%$ confidence interval for the population mean.
\end{Exa}

\begin{Sol}
For $n=9$, the degrees of freedom are $8$. Using $t_{8,0.025}=2.306$,
\[
7.8\pm 2.306\frac{1.0}{\sqrt 9}
=7.8\pm 0.769.
\]
The interval is approximately
\[
(7.031,\;8.569).
\]
The interpretation is that the method, in repeated sampling, captures the true mean reading time in about $95\%$ of comparable samples.
\end{Sol}

\begin{Rmk}{Interpretation}{}
The parameter is fixed after the population is specified. The interval is random before sampling and fixed after the data are observed.
\end{Rmk}
""",
    r"""\chapter{Hypothesis Testing and Power}

\section{The Logic of a Test}

A hypothesis test compares the observed data with what would be expected if a null model were true. The null hypothesis $H_0$ represents the reference claim. The alternative hypothesis $H_A$ represents the direction or type of departure that the study is designed to detect.

\begin{De}{Errors and significance}{}
A Type I error occurs when $H_0$ is rejected even though it is true. A Type II error occurs when $H_0$ is not rejected even though the alternative is true. The significance level $\alpha$ is the maximum allowed probability of a Type I error.
\end{De}

\section{Test Statistics and p-values}

For a population mean with unknown variance, the one-sample statistic is
\[
T=\frac{\bar X-\mu_0}{S/\sqrt n}.
\]
Under the normal model and $H_0:\mu=\mu_0$, $T$ follows a $t$ distribution with $n-1$ degrees of freedom.

\begin{De}{p-value}{}
The p-value is the probability, computed under $H_0$, of observing a test statistic at least as incompatible with $H_0$ as the observed statistic.
\end{De}

\begin{Exa}{Upper-tailed mean test}{}
Using $n=9$, $\bar x=7.8$, and $s=1.0$, test $H_0:\mu=7$ against $H_A:\mu>7$ at the $5\%$ level.
\end{Exa}

\begin{Sol}
The test statistic is
\[
t_{\mathrm{obs}}=\frac{7.8-7}{1/\sqrt 9}=2.4.
\]
With $8$ degrees of freedom, the upper critical value is $t_{8,0.05}=1.860$. Since $2.4>1.860$, the rejection rule rejects $H_0$. The data provide evidence, at the $5\%$ level, that the population mean is greater than $7$ seconds.
\end{Sol}

\section{Power}

Power measures the ability of a test to detect a specific alternative. A powerful test has a high probability of rejecting $H_0$ when the alternative value is true.

\begin{Pro}{Power of a z test}{}
For a known-variance upper-tailed test of $H_0:\mu=\mu_0$ against $H_A:\mu>\mu_0$, the rejection rule
\[
\bar X>\mu_0+z_\alpha\frac{\sigma}{\sqrt n}
\]
has power at $\mu_1>\mu_0$ equal to
\[
1-\Phi\left(z_\alpha-\frac{\mu_1-\mu_0}{\sigma/\sqrt n}\right).
\]
\end{Pro}
""",
    r"""\chapter{Independent Two-Sample Inference}

\section{Comparing Two Population Means}

Many investigations compare two populations or treatments with respect to a quantitative outcome. Independent-sample methods apply when the units in one group are different from the units in the other group.

\begin{De}{Independent two-sample design}{}
Two samples are independent when the observations in one sample provide no pairing or matching information about observations in the other sample.
\end{De}

\begin{The}{Large-sample interval for two means}{}
For independent samples, a large-sample confidence interval for $\mu_1-\mu_2$ is
\[
(\bar X_1-\bar X_2)\pm z_{\alpha/2}
\sqrt{\frac{S_1^2}{n_1}+\frac{S_2^2}{n_2}}.
\]
\end{The}

\begin{The}{Pooled t statistic}{}
If the two normal populations have a common variance $\sigma^2$, the pooled estimate is
\[
S_p^2=\frac{(n_1-1)S_1^2+(n_2-1)S_2^2}{n_1+n_2-2},
\]
and the test statistic for $H_0:\mu_1-\mu_2=\Delta_0$ is
\[
T=\frac{(\bar X_1-\bar X_2)-\Delta_0}{S_p\sqrt{1/n_1+1/n_2}},
\]
with $n_1+n_2-2$ degrees of freedom.
\end{The}

\begin{table}[htbp]
\centering
\caption{Summary statistics for two treatment groups}
\begin{tabular}{lrrr}
\toprule
Group & Sample size & Mean score & Standard deviation \\
\midrule
Treatment A & 15 & 24.2 & 5.1 \\
Treatment B & 16 & 20.4 & 4.7 \\
\bottomrule
\end{tabular}
\end{table}

\begin{Exa}{Scalp wound closure scores}{}
Two treatments are compared using independent samples. The summary statistics are shown in the preceding table.

Test whether the two population means differ at the $5\%$ level, assuming equal variances.
\end{Exa}

\begin{Sol}
The pooled variance is
\[
S_p^2=\frac{14(5.1)^2+15(4.7)^2}{29}=24.00,
\qquad S_p=4.899.
\]
The observed statistic is
\[
t_{\mathrm{obs}}=\frac{24.2-20.4}{4.899\sqrt{1/15+1/16}}=2.16.
\]
With $29$ degrees of freedom, the two-sided $5\%$ critical value is about $2.045$. Since $2.16>2.045$, the test rejects $H_0$ and concludes that the mean scores differ.
\end{Sol}
""",
    r"""\chapter{Paired Designs and Mean Differences}

\section{When Pairing Matters}

Paired data arise when the same unit is measured twice or when observations are deliberately matched. In such cases, the analysis should be based on within-pair differences rather than on two independent samples.

\begin{De}{Paired difference}{}
For paired observations $(X_i,Y_i)$, define $D_i=X_i-Y_i$. Inference about the treatment difference is inference about the mean $\mu_D=E(D_i)$.
\end{De}

\begin{The}{Paired t procedure}{}
For paired differences $D_1,\ldots,D_n$, a confidence interval for $\mu_D$ is
\[
\bar D\pm t_{n-1,\alpha/2}\frac{S_D}{\sqrt n},
\]
and the test statistic for $H_0:\mu_D=0$ is
\[
T=\frac{\bar D}{S_D/\sqrt n}.
\]
\end{The}

\begin{Rmk}{Why pairing can improve precision}{}
Pairing removes unit-to-unit variation that is common to both measurements. If paired observations are positively correlated, the variance of the difference can be much smaller than the variance obtained by comparing unrelated groups.
\end{Rmk}

\begin{Exa}{Before-and-after evaluation}{}
Ten students take a diagnostic test before and after a revision session. The after-minus-before differences have $\bar d=4.6$ and $s_D=3.2$. Test whether the session improves the mean score.
\end{Exa}

\begin{Sol}
The hypotheses are $H_0:\mu_D=0$ and $H_A:\mu_D>0$. The observed statistic is
\[
t_{\mathrm{obs}}=\frac{4.6}{3.2/\sqrt{10}}=4.55.
\]
With $9$ degrees of freedom, the upper $5\%$ critical value is $1.833$. Since $4.55>1.833$, the evidence supports a positive mean improvement.
\end{Sol}
""",
    r"""\chapter{Inference for One Proportion}

\section{Binary Data}

When each observation records success or failure, the parameter of interest is often a population proportion $p$. If $X$ counts successes in $n$ Bernoulli trials, then $\hat p=X/n$ estimates $p$.

\begin{De}{Sample proportion}{}
For binary observations $Y_i\in\{0,1\}$, the sample proportion is
\[
\hat p=\frac{1}{n}\sum_{i=1}^n Y_i.
\]
It has expectation $p$ and variance $p(1-p)/n$.
\end{De}

\begin{The}{Large-sample interval for one proportion}{}
When $n\hat p$ and $n(1-\hat p)$ are not small, an approximate $(1-\alpha)100\%$ interval for $p$ is
\[
\hat p\pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}.
\]
\end{The}

\begin{Exa}{Estimating a support rate}{}
In a sample of $200$ students, $126$ support a proposed change. Construct a $95\%$ confidence interval for the population support proportion.
\end{Exa}

\begin{Sol}
Here $\hat p=126/200=0.63$. The estimated standard error is
\[
\sqrt{\frac{0.63(0.37)}{200}}=0.0341.
\]
Using $z_{0.025}=1.96$, the interval is
\[
0.63\pm 1.96(0.0341)=(0.563,\;0.697).
\]
The estimated support rate is therefore between about $56.3\%$ and $69.7\%$.
\end{Sol}
""",
    r"""\chapter{Comparing Two Proportions}

\section{Difference of Proportions}

Two-proportion methods compare success probabilities across two independent groups. The target parameter is $p_1-p_2$.

\begin{The}{Large-sample interval for two proportions}{}
For independent samples, an approximate confidence interval for $p_1-p_2$ is
\[
(\hat p_1-\hat p_2)\pm z_{\alpha/2}
\sqrt{\frac{\hat p_1(1-\hat p_1)}{n_1}+\frac{\hat p_2(1-\hat p_2)}{n_2}}.
\]
\end{The}

\begin{The}{Pooled test for equal proportions}{}
For testing $H_0:p_1=p_2$, use the pooled estimate
\[
\hat p=\frac{x_1+x_2}{n_1+n_2}
\]
and the statistic
\[
Z=\frac{\hat p_1-\hat p_2}{\sqrt{\hat p(1-\hat p)(1/n_1+1/n_2)}}.
\]
\end{The}

\begin{Exa}{Comparing approval rates}{}
Group 1 has $72$ approvals among $120$ people. Group 2 has $55$ approvals among $110$ people. Test equality of approval probabilities at the $5\%$ level.
\end{Exa}

\begin{Sol}
The sample proportions are $\hat p_1=0.600$ and $\hat p_2=0.500$. The pooled estimate is
\[
\hat p=\frac{72+55}{120+110}=0.5522.
\]
Thus
\[
z_{\mathrm{obs}}=
\frac{0.600-0.500}{\sqrt{0.5522(0.4478)(1/120+1/110)}}=1.52.
\]
The two-sided $5\%$ critical values are $\pm1.96$. Since $1.52$ is not beyond $1.96$, the data do not provide sufficient evidence of different approval probabilities.
\end{Sol}
""",
    r"""\chapter{Computing for Statistical Modelling in R}

\section{Computation as Part of Modelling}

Statistical computing supports modelling by making data cleaning, numerical calculation, graphical inspection, and model fitting reproducible. The purpose is not merely to obtain software output, but to connect output with statistical reasoning.

\begin{De}{Reproducible analysis}{}
A reproducible analysis is one in which the data, code, model choices, and conclusions can be inspected and rerun to obtain the same results.
\end{De}

\begin{table}[htbp]
\centering
\caption{Common stages in a statistical computing workflow}
\begin{tabular}{lll}
\toprule
Stage & Statistical purpose & Typical R action \\
\midrule
Import & Create the data frame & read data from a file \\
Inspect & Detect structure and anomalies & summarize and plot variables \\
Model & Estimate parameters & fit regression or ANOVA models \\
Diagnose & Check assumptions & inspect residual displays \\
Report & Communicate inference & present estimates and uncertainty \\
\bottomrule
\end{tabular}
\end{table}

\begin{Rmk}{Software and inference}{}
Software computes estimates and test statistics, but the analyst is responsible for choosing an appropriate model, checking assumptions, and interpreting the results in context.
\end{Rmk}

\begin{Exa}{Reading model output}{}
A fitted model reports an estimated slope of $2.4$ with standard error $0.6$. Interpret the t statistic for testing whether the slope is zero.
\end{Exa}

\begin{Sol}
The statistic is
\[
t_{\mathrm{obs}}=\frac{2.4-0}{0.6}=4.0.
\]
A value this far from zero indicates that the estimated slope is large relative to its sampling uncertainty. If the residual degrees of freedom are moderately large, the two-sided p-value will be small, providing evidence of a nonzero linear association.
\end{Sol}
""",
    r"""\chapter{Simple Linear Regression}

\section{The Regression Model}

Regression analysis studies how the conditional mean of a response changes with explanatory variables. In simple linear regression there is one explanatory variable.

\begin{De}{Simple linear regression model}{}
The model is
\[
Y_i=\beta_0+\beta_1 x_i+\varepsilon_i,\qquad i=1,\ldots,n,
\]
where $E(\varepsilon_i)=0$, $\operatorname{Var}(\varepsilon_i)=\sigma^2$, and the errors are independent.
\end{De}

\begin{The}{Least-squares estimators}{}
The least-squares estimators are
\[
\hat\beta_1=\frac{S_{xy}}{S_{xx}},\qquad
\hat\beta_0=\bar y-\hat\beta_1\bar x,
\]
where
\[
S_{xx}=\sum_{i=1}^n(x_i-\bar x)^2,\qquad
S_{xy}=\sum_{i=1}^n(x_i-\bar x)(y_i-\bar y).
\]
\end{The}

\begin{Exa}{Tree height and diameter}{}
For five trees, suppose $\bar x=10$, $\bar y=18$, $S_{xx}=40$, and $S_{xy}=96$, where $x$ is diameter and $y$ is height. Fit the least-squares line.
\end{Exa}

\begin{Sol}
The slope is
\[
\hat\beta_1=\frac{96}{40}=2.4.
\]
The intercept is
\[
\hat\beta_0=18-2.4(10)=-6.
\]
The fitted line is
\[
\hat y=-6+2.4x.
\]
For each additional unit of diameter, the fitted mean height increases by $2.4$ units.
\end{Sol}
""",
    r"""\chapter{Multiple Linear Regression}

\section{Several Explanatory Variables}

Multiple regression extends simple regression by allowing several predictors to enter the mean response. The model remains linear in the unknown coefficients even if transformed variables are included.

\begin{De}{Multiple linear regression model}{}
For predictors $x_{i1},\ldots,x_{ip}$, the model is
\[
Y_i=\beta_0+\beta_1x_{i1}+\cdots+\beta_px_{ip}+\varepsilon_i.
\]
In matrix notation this is $\mathbf Y=X\boldsymbol\beta+\boldsymbol\varepsilon$.
\end{De}

\begin{Pro}{Least-squares normal equations}{}
The least-squares estimator satisfies
\[
X'X\hat{\boldsymbol\beta}=X'\mathbf Y.
\]
If $X'X$ is nonsingular, then
\[
\hat{\boldsymbol\beta}=(X'X)^{-1}X'\mathbf Y.
\]
\end{Pro}

\begin{Exa}{Housing price model}{}
A model uses house size $x_1$ and land area $x_2$ to predict price $Y$:
\[
E(Y)=\beta_0+\beta_1x_1+\beta_2x_2.
\]
Suppose the fitted equation is $\hat y=42+0.80x_1+0.15x_2$. Interpret the coefficients.
\end{Exa}

\begin{Sol}
Holding land area fixed, a one-unit increase in house size is associated with an estimated $0.80$ unit increase in mean price. Holding house size fixed, a one-unit increase in land area is associated with an estimated $0.15$ unit increase in mean price. The intercept is the fitted mean when both predictors equal zero; whether it has practical meaning depends on whether that point is realistic.
\end{Sol}
""",
    r"""\chapter{Polynomial Regression and Model Comparison}

\section{Linear Models with Curvature}

A regression model can be linear in the coefficients while nonlinear in the original predictor. Polynomial terms allow the fitted mean to bend.

\begin{De}{Polynomial regression}{}
A polynomial regression of degree $k$ has mean function
\[
E(Y\mid x)=\beta_0+\beta_1x+\beta_2x^2+\cdots+\beta_kx^k.
\]
It is a linear model because the unknown coefficients enter linearly.
\end{De}

\begin{Rmk}{Centering}{}
When polynomial terms such as $x$ and $x^2$ are used together, centering $x$ can reduce numerical collinearity and make the intercept more interpretable.
\end{Rmk}

\section{Nested Model Tests}

\begin{The}{Partial F test}{}
For nested models, the statistic
\[
F=\frac{(\operatorname{SSE}_R-\operatorname{SSE}_F)/(d_R-d_F)}
{\operatorname{SSE}_F/d_F}
\]
tests whether the additional terms in the full model improve fit beyond the reduced model.
\end{The}

\begin{Exa}{Testing a quadratic term}{}
A linear model has $\operatorname{SSE}_R=95.4$ with $18$ error degrees of freedom. A quadratic model has $\operatorname{SSE}_F=72.0$ with $17$ error degrees of freedom. Test whether the quadratic term improves the model.
\end{Exa}

\begin{Sol}
The statistic is
\[
F=\frac{(95.4-72.0)/(18-17)}{72.0/17}
=\frac{23.4}{4.235}=5.53.
\]
Comparing this with an $F_{1,17}$ distribution, the evidence supports including the quadratic term at the $5\%$ level because the statistic exceeds the usual critical value of about $4.45$.
\end{Sol}
""",
    r"""\chapter{Least-Squares Estimators and Residuals}

\section{Properties of the Fitted Line}

Under the simple linear regression assumptions, the least-squares estimators are unbiased and their variances depend on the spread of the predictor values.

\begin{The}{Moments of least-squares estimators}{}
If $Y_i$ are independent with $E(Y_i)=\beta_0+\beta_1x_i$ and $\operatorname{Var}(Y_i)=\sigma^2$, then
\[
E(\hat\beta_0)=\beta_0,\qquad E(\hat\beta_1)=\beta_1,
\]
\[
\operatorname{Var}(\hat\beta_1)=\frac{\sigma^2}{S_{xx}},
\qquad
\operatorname{Var}(\hat\beta_0)=\sigma^2\left(\frac1n+\frac{\bar x^2}{S_{xx}}\right).
\]
\end{The}

\begin{The}{Prediction of the mean response}{}
For $x_0$, the fitted mean is $\hat y_0=\hat\beta_0+\hat\beta_1x_0$ and
\[
\operatorname{Var}(\hat y_0)=
\sigma^2\left\{\frac1n+\frac{(x_0-\bar x)^2}{S_{xx}}\right\}.
\]
\end{The}

\begin{De}{Residual}{}
The residual for observation $i$ is
\[
e_i=y_i-\hat y_i.
\]
Residuals estimate the unobserved model errors and are used to diagnose model assumptions.
\end{De}

\begin{Exa}{Variance of a predicted mean}{}
Suppose $n=20$, $\bar x=5$, $S_{xx}=80$, and $\hat\sigma^2=9$. Find the estimated variance of the fitted mean at $x_0=7$.
\end{Exa}

\begin{Sol}
Substitute into the formula:
\[
\widehat{\operatorname{Var}}(\hat y_0)
 =9\left\{\frac1{20}+\frac{(7-5)^2}{80}\right\}
 =9(0.05+0.05)=0.90.
\]
The estimated standard error of the fitted mean is $\sqrt{0.90}=0.949$.
\end{Sol}
""",
    r"""\chapter{One-Way Analysis of Variance}

\section{Comparing Several Means}

One-way analysis of variance compares the mean response across several groups formed by one categorical factor. Rather than performing many pairwise tests, ANOVA uses a single decomposition of variation.

\begin{De}{One-way ANOVA model}{}
For treatment group $j$ and observation $i$,
\[
Y_{ij}=\mu+\tau_j+\varepsilon_{ij},
\]
where $\tau_j$ is the effect of treatment $j$ and the errors are independent with common variance $\sigma^2$.
\end{De}

\begin{The}{ANOVA decomposition}{}
The total sum of squares decomposes as
\[
\operatorname{SST}=\operatorname{SSTR}+\operatorname{SSE},
\]
where treatment variation measures differences among group means and error variation measures variation within groups.
\end{The}

\begin{table}[htbp]
\centering
\caption{One-way ANOVA table}
\begin{tabular}{lrrrr}
\toprule
Source & df & Sum of squares & Mean square & F \\
\midrule
Treatment & $k-1$ & SSTR & MSTR & MSTR/MSE \\
Error & $N-k$ & SSE & MSE &  \\
Total & $N-1$ & SST &  &  \\
\bottomrule
\end{tabular}
\end{table}

\begin{Exa}{Three marketing strategies}{}
An experiment compares three strategies and gives $\operatorname{SSTR}=48$ and $\operatorname{SSE}=72$ with $k=3$ groups and $N=18$ observations. Test equality of means.
\end{Exa}

\begin{Sol}
The degrees of freedom are $2$ for treatment and $15$ for error. Thus
\[
\operatorname{MSTR}=\frac{48}{2}=24,\qquad
\operatorname{MSE}=\frac{72}{15}=4.8,
\]
and
\[
F_{\mathrm{obs}}=\frac{24}{4.8}=5.0.
\]
Against an $F_{2,15}$ reference distribution, this is large enough to reject equality at the $5\%$ level. At least one group mean differs.
\end{Sol}
""",
    r"""\chapter{Two-Way Analysis of Variance}

\section{Two Factors and Blocking}

Two-way ANOVA studies the effect of two categorical factors on a quantitative response. In a randomized block design, one factor is often the treatment of interest and the other is a blocking factor used to remove nuisance variation.

\begin{De}{Additive two-way model}{}
The additive two-way model is
\[
Y_{ij}=\mu+\alpha_i+\beta_j+\varepsilon_{ij},
\]
where $\alpha_i$ is the effect of treatment $i$ and $\beta_j$ is the effect of block $j$.
\end{De}

\begin{Rmk}{Treatment and block hypotheses}{}
The treatment hypothesis asks whether all treatment effects are equal. The block hypothesis asks whether the blocking factor explains systematic variation. Testing blocks is usually secondary to improving precision for treatment comparisons.
\end{Rmk}

\begin{table}[htbp]
\centering
\caption{Illustrative two-way ANOVA layout}
\begin{tabular}{lrrr}
\toprule
Block & Accounting & Marketing & Finance \\
\midrule
1 & 41 & 45 & 51 \\
2 & 36 & 38 & 45 \\
3 & 27 & 33 & 31 \\
4 & 32 & 29 & 35 \\
5 & 26 & 31 & 32 \\
\bottomrule
\end{tabular}
\end{table}

\begin{Exa}{Testing treatment differences}{}
In a two-way additive ANOVA with three treatments and five blocks, suppose $\operatorname{SSTR}=210$ and $\operatorname{SSE}=160$. Test for treatment differences.
\end{Exa}

\begin{Sol}
Treatment degrees of freedom are $3-1=2$. Error degrees of freedom are $(3-1)(5-1)=8$ for the no-replication additive model. Hence
\[
\operatorname{MSTR}=\frac{210}{2}=105,\qquad
\operatorname{MSE}=\frac{160}{8}=20,
\]
and
\[
F_{\mathrm{obs}}=\frac{105}{20}=5.25.
\]
This should be compared with $F_{2,8}$. At the $5\%$ level the critical value is about $4.46$, so the treatment means are not all equal.
\end{Sol}
""",
    r"""\chapter{Maximum Likelihood Estimation}

\section{Likelihood as a Function of the Parameter}

Maximum likelihood estimation chooses parameter values that make the observed data most probable under the assumed model. For independent observations, the likelihood is the product of the model densities or mass functions evaluated at the observed values.

\begin{De}{Likelihood and log-likelihood}{}
For data $y_1,\ldots,y_n$ with model $f(y;\theta)$, the likelihood is
\[
L(\theta;\mathbf y)=\prod_{i=1}^n f(y_i;\theta),
\]
and the log-likelihood is $\ell(\theta)=\log L(\theta;\mathbf y)$.
\end{De}

\begin{Rmk}{Why log-likelihood is used}{}
The logarithm changes products into sums and preserves the maximizer because it is a monotone transformation.
\end{Rmk}

\begin{Exa}{Coin tossing}{}
A coin is tossed independently $10$ times and produces $6$ heads. Find the maximum likelihood estimate of the probability $p$ of heads.
\end{Exa}

\begin{Sol}
The likelihood is proportional to
\[
L(p)\propto p^6(1-p)^4.
\]
The log-likelihood is
\[
\ell(p)=6\log p+4\log(1-p)+C.
\]
Differentiate:
\[
\ell'(p)=\frac6p-\frac4{1-p}.
\]
Setting this equal to zero gives $6(1-p)=4p$, so $p=0.6$. Therefore $\hat p_{\mathrm{MLE}}=0.6$.
\end{Sol}

\begin{The}{MLE for a normal mean with known variance}{}
If $Y_i\sim N(\mu,\sigma^2)$ independently and $\sigma^2$ is known, then the maximum likelihood estimator of $\mu$ is $\hat\mu=\bar Y$.
\end{The}
""",
    r"""\chapter{Fisher Information and Likelihood Examples}

\section{Information in a Model}

Fisher information measures the curvature of the log-likelihood and quantifies how much information the sample carries about a parameter. Sharper likelihoods correspond to more precise estimators.

\begin{De}{Fisher information}{}
For one observation with log-likelihood $\ell(\theta)$, the Fisher information is
\[
I(\theta)=E\left[\left\{\frac{\partial}{\partial\theta}\ell(\theta)\right\}^2\right]
=-E\left[\frac{\partial^2}{\partial\theta^2}\ell(\theta)\right],
\]
when the regularity conditions justify the equality.
\end{De}

\begin{Exa}{Poisson maximum likelihood}{}
Let $Y_1,\ldots,Y_n$ be independent Poisson random variables with mean $\lambda$. Find the MLE of $\lambda$.
\end{Exa}

\begin{Sol}
The likelihood is
\[
L(\lambda)=\prod_{i=1}^n \frac{\lambda^{y_i}e^{-\lambda}}{y_i!}.
\]
The log-likelihood is
\[
\ell(\lambda)=\left(\sum_{i=1}^n y_i\right)\log\lambda-n\lambda-\sum_{i=1}^n\log(y_i!).
\]
Differentiate:
\[
\ell'(\lambda)=\frac{\sum y_i}{\lambda}-n.
\]
Solving $\ell'(\lambda)=0$ gives
\[
\hat\lambda=\bar Y.
\]
\end{Sol}

\begin{Exa}{Fisher information for the Poisson mean}{}
Find the Fisher information in one Poisson observation.
\end{Exa}

\begin{Sol}
For one observation,
\[
\ell(\lambda)=y\log\lambda-\lambda-\log(y!),
\qquad
\ell''(\lambda)=-\frac{y}{\lambda^2}.
\]
Therefore
\[
I(\lambda)=-E\{\ell''(\lambda)\}
=E\left(\frac{Y}{\lambda^2}\right)
=\frac{\lambda}{\lambda^2}
=\frac1\lambda.
\]
For $n$ independent observations, the information is $n/\lambda$.
\end{Sol}
""",
]


PROBLEM_CHAPTERS = [
    (
        "Point Estimation and Mean Squared Error",
        r"""\chapter{Point Estimation and Mean Squared Error}

\begin{Exa}{Bias correction for a linear estimator}{}
Suppose $E(\hat\theta)=a+b\theta$ with $b\ne0$. Construct an unbiased estimator of $\theta$ and compute its variance in terms of $\operatorname{Var}(\hat\theta)$.
\end{Exa}

\begin{Sol}
Define
\[
\hat\theta^{\,*}=\frac{\hat\theta-a}{b}.
\]
Then
\[
E(\hat\theta^{\,*})=\frac{E(\hat\theta)-a}{b}=\frac{a+b\theta-a}{b}=\theta.
\]
For the variance,
\[
\operatorname{Var}(\hat\theta^{\,*})
=\operatorname{Var}\left(\frac{\hat\theta-a}{b}\right)
=\frac{1}{b^2}\operatorname{Var}(\hat\theta).
\]
The constant $a$ affects bias but not variance.
\end{Sol}

\begin{Exa}{Comparing two unbiased estimators}{}
Two estimators $\hat\theta_1$ and $\hat\theta_2$ are unbiased for $\theta$. Their variances are $4/n$ and $9/n$, respectively. Which estimator is preferred under mean squared error?
\end{Exa}

\begin{Sol}
Because both estimators are unbiased,
\[
\operatorname{MSE}(\hat\theta_j)=\operatorname{Var}(\hat\theta_j).
\]
Thus
\[
\operatorname{MSE}(\hat\theta_1)=\frac4n,\qquad
\operatorname{MSE}(\hat\theta_2)=\frac9n.
\]
Since $4/n<9/n$, $\hat\theta_1$ has smaller mean squared error and is preferred under this criterion.
\end{Sol}
""",
    ),
    (
        "One-Sample Inference",
        r"""\chapter{One-Sample Inference}

\begin{Exa}{Two-sided confidence interval for a mean}{}
A sample of size $n=16$ has $\bar x=52.4$ and $s=8.0$. Construct a $95\%$ confidence interval for the population mean.
\end{Exa}

\begin{Sol}
Use the one-sample $t$ interval with $15$ degrees of freedom:
\[
\bar x\pm t_{15,0.025}\frac{s}{\sqrt n}.
\]
With $t_{15,0.025}=2.131$,
\[
52.4\pm 2.131\frac{8.0}{4}
=52.4\pm 4.262.
\]
The interval is
\[
(48.138,\;56.662).
\]
\end{Sol}

\begin{Exa}{Upper-tailed test for study time}{}
A sample of $25$ students reports mean weekly study time $\bar x=7.8$ hours with $s=2.0$ hours. Test $H_0:\mu=7$ against $H_A:\mu>7$ at the $5\%$ level.
\end{Exa}

\begin{Sol}
The statistic is
\[
t_{\mathrm{obs}}=\frac{7.8-7}{2.0/\sqrt{25}}=\frac{0.8}{0.4}=2.0.
\]
The degrees of freedom are $24$. The upper $5\%$ critical value is approximately $1.711$. Since $2.0>1.711$, reject $H_0$. The sample provides evidence that the mean weekly study time exceeds $7$ hours.
\end{Sol}
""",
    ),
    (
        "Two-Sample and Paired Procedures",
        r"""\chapter{Two-Sample and Paired Procedures}

\begin{Exa}{Independent two-sample test}{}
Two independent groups have $(n_1,\bar x_1,s_1)=(15,24.2,5.1)$ and $(n_2,\bar x_2,s_2)=(16,20.4,4.7)$. Assuming equal variances, test $H_0:\mu_1=\mu_2$ against a two-sided alternative.
\end{Exa}

\begin{Sol}
The pooled variance is
\[
S_p^2=\frac{14(5.1)^2+15(4.7)^2}{29}=24.00,
\qquad S_p=4.899.
\]
The statistic is
\[
t_{\mathrm{obs}}=\frac{24.2-20.4}{4.899\sqrt{1/15+1/16}}=2.16.
\]
With $29$ degrees of freedom, the two-sided $5\%$ critical value is about $2.045$. Since $2.16>2.045$, reject equality of means.
\end{Sol}

\begin{Exa}{Paired improvement test}{}
For $10$ paired observations, the after-minus-before differences have $\bar d=4.6$ and $s_D=3.2$. Test whether the mean difference is positive.
\end{Exa}

\begin{Sol}
The statistic is
\[
t_{\mathrm{obs}}=\frac{4.6}{3.2/\sqrt{10}}=4.55.
\]
With $9$ degrees of freedom, the upper $5\%$ critical value is $1.833$. Since $4.55>1.833$, the mean difference is significantly positive.
\end{Sol}
""",
    ),
    (
        "Proportion Problems",
        r"""\chapter{Proportion Problems}

\begin{Exa}{Confidence interval for one proportion}{}
In a sample of $200$ people, $126$ support a policy. Construct a $95\%$ interval for the true support proportion.
\end{Exa}

\begin{Sol}
The sample proportion is $\hat p=126/200=0.63$. The standard error is
\[
\sqrt{\frac{0.63(0.37)}{200}}=0.0341.
\]
Therefore
\[
0.63\pm 1.96(0.0341)=(0.563,\;0.697).
\]
\end{Sol}

\begin{Exa}{Test for two proportions}{}
Group 1 has $72$ successes out of $120$ trials and Group 2 has $55$ successes out of $110$ trials. Test $H_0:p_1=p_2$ against a two-sided alternative.
\end{Exa}

\begin{Sol}
The estimates are $\hat p_1=0.600$ and $\hat p_2=0.500$. The pooled estimate is
\[
\hat p=\frac{72+55}{120+110}=0.5522.
\]
Thus
\[
z_{\mathrm{obs}}=
\frac{0.600-0.500}
{\sqrt{0.5522(0.4478)(1/120+1/110)}}=1.52.
\]
Since $|1.52|<1.96$, do not reject $H_0$ at the $5\%$ level.
\end{Sol}
""",
    ),
    (
        "Regression Problems",
        r"""\chapter{Regression Problems}

\begin{Exa}{Least-squares line}{}
For a simple regression data set, $\bar x=10$, $\bar y=18$, $S_{xx}=40$, and $S_{xy}=96$. Find the fitted line and predict the response at $x=12$.
\end{Exa}

\begin{Sol}
The slope is $\hat\beta_1=S_{xy}/S_{xx}=96/40=2.4$. The intercept is
\[
\hat\beta_0=\bar y-\hat\beta_1\bar x=18-2.4(10)=-6.
\]
The fitted line is $\hat y=-6+2.4x$. At $x=12$,
\[
\hat y=-6+2.4(12)=22.8.
\]
\end{Sol}

\begin{Exa}{Partial F test}{}
A reduced regression model has $\operatorname{SSE}_R=95.4$ with $18$ error degrees of freedom. A full model has $\operatorname{SSE}_F=72.0$ with $17$ error degrees of freedom. Test the added term.
\end{Exa}

\begin{Sol}
The partial F statistic is
\[
F=\frac{(95.4-72.0)/(18-17)}{72.0/17}=5.53.
\]
The reference distribution is $F_{1,17}$. Since $5.53$ exceeds the approximate $5\%$ critical value $4.45$, the added term improves the model.
\end{Sol}
""",
    ),
    (
        "ANOVA Problems",
        r"""\chapter{ANOVA Problems}

\begin{Exa}{One-way ANOVA table}{}
For three groups with $N=18$, suppose $\operatorname{SSTR}=48$ and $\operatorname{SSE}=72$. Complete the test statistic for equality of means.
\end{Exa}

\begin{Sol}
Treatment degrees of freedom are $3-1=2$, and error degrees of freedom are $18-3=15$. Hence
\[
\operatorname{MSTR}=48/2=24,\qquad
\operatorname{MSE}=72/15=4.8.
\]
The statistic is
\[
F_{\mathrm{obs}}=24/4.8=5.0.
\]
The null hypothesis of equal group means is rejected at the $5\%$ level if this exceeds $F_{2,15,0.05}$.
\end{Sol}

\begin{Exa}{Two-way treatment test}{}
In a two-way additive layout with three treatments and five blocks, $\operatorname{SSTR}=210$ and $\operatorname{SSE}=160$. Test treatment equality.
\end{Exa}

\begin{Sol}
The treatment degrees of freedom are $2$. Error degrees of freedom are $(3-1)(5-1)=8$. Therefore
\[
\operatorname{MSTR}=210/2=105,\qquad \operatorname{MSE}=160/8=20,
\]
and
\[
F_{\mathrm{obs}}=105/20=5.25.
\]
Since $5.25$ exceeds the usual $5\%$ critical value for $F_{2,8}$, the treatment means are not all equal.
\end{Sol}
""",
    ),
    (
        "Likelihood Problems",
        r"""\chapter{Likelihood Problems}

\begin{Exa}{Poisson likelihood}{}
Let $Y_1,\ldots,Y_n$ be independent Poisson observations with mean $\lambda$. Derive the MLE of $\lambda$.
\end{Exa}

\begin{Sol}
The likelihood is
\[
L(\lambda)=\prod_{i=1}^n\frac{\lambda^{y_i}e^{-\lambda}}{y_i!}.
\]
The log-likelihood is
\[
\ell(\lambda)=\left(\sum y_i\right)\log\lambda-n\lambda-\sum\log(y_i!).
\]
Differentiate:
\[
\ell'(\lambda)=\frac{\sum y_i}{\lambda}-n.
\]
Setting the derivative equal to zero gives $\hat\lambda=\bar Y$.
\end{Sol}

\begin{Exa}{Normal mean and variance}{}
For independent $Y_i\sim N(\mu,\sigma^2)$, derive the likelihood estimators of $\mu$ and $\sigma^2$.
\end{Exa}

\begin{Sol}
The log-likelihood is, up to a constant,
\[
\ell(\mu,\sigma^2)=-\frac n2\log\sigma^2-\frac{1}{2\sigma^2}\sum_{i=1}^n(y_i-\mu)^2.
\]
Differentiating with respect to $\mu$ gives
\[
\frac{\partial \ell}{\partial\mu}
=\frac{1}{\sigma^2}\sum_{i=1}^n(y_i-\mu).
\]
Setting this equal to zero yields $\hat\mu=\bar Y$. Differentiating with respect to $\sigma^2$ and substituting $\hat\mu$ gives
\[
\hat\sigma^2_{\mathrm{MLE}}=\frac1n\sum_{i=1}^n(Y_i-\bar Y)^2.
\]
The denominator is $n$ for the likelihood estimator.
\end{Sol}
""",
    ),
]


def build_full_book() -> Path:
    project = prepare_project("SMI-Thomas-Latex-Book-Rebuilt")
    chapters = []
    for index, ((pdf_name, title), content) in enumerate(zip(PDF_ORDER, FULL_CHAPTERS), start=1):
        slug = slugify(title)
        chapter_name = f"{index:02d}_{slug}.tex"
        source_name = f"{index:02d}_{slug}.source.md"
        (project / "chapters" / chapter_name).write_text(content.strip() + "\n", encoding="utf-8")
        source_path = ROOT / pdf_name
        if source_path.exists():
            source_text = extract_pdf(source_path)
        else:
            source_text = f"Missing source: {pdf_name}"
        (project / "sources" / source_name).write_text(source_text, encoding="utf-8")
        chapters.append(
            {
                "index": index,
                "source_name": pdf_name,
                "source_path": str(source_path.resolve()),
                "source_markdown": f"sources/{source_name}",
                "chapter_path": f"chapters/{chapter_name}",
                "chapter_input": f"chapters/{chapter_name[:-4]}",
                "status": "textbook_reconstructed",
            }
        )

    metadata = {
        "title": "Statistical Modelling and Inference",
        "author": "Dr. Waqar Hafeez",
        "publisher": "Ocean University of China",
        "date": "Spring 2026",
        "part": "Textbook Reconstruction",
    }
    write_main(project, metadata, chapters)
    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project": str(project.resolve()),
        "template_source": "local-marker-Thomas-latex-copy",
        "chapter_count": len(chapters),
        "status": "textbook_reconstructed",
        "chapters": chapters,
    }
    (project / "conversion_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (project / "README.md").write_text(
        "# Statistical Modelling and Inference\n\n"
        "Rebuilt textbook-style Thomas LaTeX book. Compile with `latexmk -xelatex main.tex`.\n",
        encoding="utf-8",
    )
    return project


def build_problem_book() -> Path:
    project = prepare_project("SMI-Exercise-Solutions-Book")
    chapters = []
    source_map = "\n".join(f"- {pdf}: {title}" for pdf, title in PDF_ORDER)
    (project / "sources" / "problem_source_map.source.md").write_text(source_map, encoding="utf-8")

    for index, (title, content) in enumerate(PROBLEM_CHAPTERS, start=1):
        slug = slugify(title)
        chapter_name = f"{index:02d}_{slug}.tex"
        (project / "chapters" / chapter_name).write_text(content.strip() + "\n", encoding="utf-8")
        chapters.append(
            {
                "index": index,
                "source_name": "SMI course source set",
                "source_path": str(ROOT.resolve()),
                "source_markdown": "sources/problem_source_map.source.md",
                "chapter_path": f"chapters/{chapter_name}",
                "chapter_input": f"chapters/{chapter_name[:-4]}",
                "status": "textbook_reconstructed",
            }
        )

    metadata = {
        "title": "Statistical Modelling and Inference: Worked Problems and Solutions",
        "author": "Dr. Waqar Hafeez",
        "publisher": "Ocean University of China",
        "date": "Spring 2026",
        "part": "Worked Problems and Solutions",
    }
    write_main(project, metadata, chapters)
    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project": str(project.resolve()),
        "template_source": "local-marker-Thomas-latex-copy",
        "chapter_count": len(chapters),
        "status": "textbook_reconstructed",
        "chapters": chapters,
    }
    (project / "conversion_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (project / "README.md").write_text(
        "# Statistical Modelling and Inference: Worked Problems and Solutions\n\n"
        "Standalone Thomas LaTeX book containing worked problems with detailed solutions. "
        "Compile with `latexmk -xelatex main.tex`.\n",
        encoding="utf-8",
    )
    return project


def main() -> None:
    if not TEMPLATE_DIR.exists():
        raise FileNotFoundError(TEMPLATE_DIR)
    full = build_full_book()
    problems = build_problem_book()
    print(full)
    print(problems)


if __name__ == "__main__":
    main()
