# Combinatorial Portfolios and a Discrete Scenario Tree

**How many equal-weight portfolios exist when you pick k stocks from a universe, and how do their returns behave across discrete macro scenarios?** This project counts the portfolios exactly and measures how risk falls as k grows. It then builds a three-stage scenario tree (US rates, then oil, then the dollar) from three years of weekly data and uses it to choose between three candidate portfolios. Two Spanish Excel workbooks in `excel/` teach the counting and tree methods with native formulas: COMBINAT, PERMUTACIONES, DISTR.HIPERGEOM.N and SUMAPRODUCTO.

All numbers come from `outputs/metrics.json`.

![Return vs volatility](outputs/charts/return_vs_volatility.png)

## Results

The universe is my personal list of 85 stocks, not an index's components. Three Abu Dhabi listings (EAND.AE, FAB.AE, IHC.AE) have no Yahoo data, which leaves 82 stocks from 25 countries, 28 of them US companies. Returns are weekly and in USD, from December 2023 to December 2026 (156 weeks).

1. **Counting.**
   - There are 27,285,336 ways to pick 5 of the 82 stocks for an equal-weight portfolio. Order does not matter, so this is a combination, C(82, 5).
   - Ranking 5 picks in order gives 3,274,240,320 ways: P(82, 5) = C(82, 5) · 5!.
   - The count peaks at k = 41 with 4.2 × 10^23 portfolios, so no study can try them all; the analysis samples instead.
   - A random 5-stock portfolio includes at least one Colombian stock (Ecopetrol, Bancolombia or Grupo Aval) with probability 1 − C(79, 5)/C(82, 5) = 17.40%.
2. **Diversification follows an exact formula.** The average variance of a random k-stock equal-weight portfolio is σ²/k + (1 − 1/k)·cov, where σ² is the average variance of one stock and cov the average covariance between two.
   - Enumerating all 3,321 two-stock and 88,560 three-stock portfolios matches the formula to the last digit.
   - Average volatility falls from 31.9% for a single stock to 19.2% with five, 16.7% with ten and 14.0% with all 82. It can never go below 13.6%, the risk the stocks share.
   - The spread of expected returns across portfolios shrinks with the finite-population correction (σ²/k)·(n − k)/(n − 1). This is the same correction as for sampling without replacement in the course.
3. **The scenario tree.**
   - Stage 1 splits weeks into terciles of the change in the US 10-year yield: rates fall when the yield moves 4.6 bp or more down, rise above +5.5 bp, and are flat in between.
   - Stage 2 is whether oil rose that week, and stage 3 whether the dollar index rose.
   - Each branch probability is the share of weeks that took it, given the path before it. The 12 leaves sum to 1. The most common leaf is "rates rise, oil up, dollar strengthens", at 14.7% of weeks.
4. **The decision depends on the criterion.** Three 5-stock candidates:
   - **Best historical Sharpe** (SK Hynix, Bancolombia, DBS, Emirates NBD, Coca-Cola): the highest expected weekly return, 0.77%, but a worst scenario of -0.47%.
   - **Lowest volatility** (ICBC, Saudi Aramco, Berkshire, DBS, Coca-Cola): an expected 0.37% a week and a worst scenario of only -0.15%.
   - **Colombia + LatAm fintech** (Grupo Aval, Bancolombia, Ecopetrol, MercadoLibre, Nu): an expected 0.34% a week, with a worst scenario of -3.48% a week when rates fall, oil rises and the dollar strengthens.

   Expected value picks the first portfolio, and the worst case (maximin) picks the second. The first was chosen by looking at the same three years, so its edge is inflated by selection bias. The worst case does not have that problem.

![Diversification](outputs/charts/diversification.png)

![Scenario decision](outputs/charts/scenario_decision.png)

![Counts](outputs/charts/portfolio_counts.png)

![3D](outputs/charts/portfolios_3d.png)

## Excel workbooks (Spanish, `excel/`)

- **`79_Teoria_Conteo.xlsx`**, the theory:
  - each counting rule with a live example on the real universe: multiplication principle, factorial, permutations, combinations with and without repetition, classical probability, "at least one", "exactly j from a group";
  - the three-stage tree, and discrete expected value and variance;
  - the exam traps: does order matter, repetition, double counting, joint vs conditional branches, hypergeometric vs binomial, annualizing with 52 and √52, variance in %²;
  - a phrase translator and the Spanish Excel functions.
- **`79_Esqueleto_Carteras.xlsx`**, the worked model:
  - the counts for every k, and the restricted counts by sector, including inclusion-exclusion;
  - the 12-path tree with conditional probabilities, total probability and Bayes;
  - the three candidates across scenarios with SUMAPRODUCTO, standard deviation, worst case, and the choice under each criterion;
  - the diversification formula with a chart;
  - six exam-style exercises with answers.

## How it works

- `src/fetch.py` downloads weekly prices, FX rates and three macro proxies from Yahoo Finance: the 10-year Treasury yield, WTI oil and the dollar index.
- `src/data.py` converts every stock to USD and computes log returns.
- `src/portfolio.py` holds the exact counts, equal-weight statistics and scenario-tree statistics. `src/run.py` estimates the tree, enumerates the portfolios for k = 2 and 3, samples 60,000 random 5-stock portfolios, and evaluates the candidates.
- **App (`outputs/portfolio_combinatorics.html`).**
  - Exact counts for any k (BigInt, so C(82, 41) is exact).
  - Build a portfolio and see its expected return, volatility and return in each of the 12 scenarios.
  - Its position among 3,000 random portfolios, and the probability tree as a sunburst.

## Checks

- **`tests/test_portfolio.py` (pytest, 6 tests):**
  - counting identities: P = C·k!, the sum of C(n, k) is 2^n, and "at least one" counted two ways;
  - the average-variance and mean-spread formulas match full enumeration;
  - scenario statistics on a hand-worked example;
  - path probabilities are the product of the conditionals and sum to 1;
  - the Excel workbook, recalculated, agrees with Python;
  - the README's numbers match `metrics.json`.
- **`tests/parity_test.js` (Node and Playwright):**
  - `app/portfolio.js` reproduces 28 exact counts and the statistics of 53 portfolios (worst gap 7e-18).
  - The page shows C(82, 41) and the candidates' numbers without errors.

## Limitations

- **Mean returns are noisy.** Three years of weekly means are noisy; the scenario returns of the least common leaf rest on 6 weeks.
- **The tree is empirical.** The tree describes past co-movement and is not a forecast.
- **Equal weights only.** Optimized weights are in my portfolio-optimizer and cvar-portfolio-optimization projects.

## Development process and use of AI

I scoped the project, chose the scenario stages and decided what the workbooks should drill for the course's exams. I built it with Claude (Anthropic) as a coding assistant. It helped write the data pipeline, the counting and scenario code, the workbooks, the app, the tests and this README. Every number here is produced by the code and checked by the tests.

## Run

```bash
pip install -r requirements.txt
python src/fetch.py       # data/raw (not committed)
python src/run.py         # outputs/metrics.json and the app
python src/excel.py       # excel/*.xlsx
python src/charts.py
pytest -q
```

## Sources

- Yahoo Finance via `yfinance`: weekly prices, FX rates, ^TNX (10-year Treasury yield), CL=F (WTI crude), DX-Y.NYB (US dollar index).
