import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import portfolio as P  # noqa: E402


def test_counting_identities():
    for n in (5, 12, 82):
        for k in range(n + 1):
            assert P.perm(n, k) == P.comb(n, k) * math.factorial(k)
        assert sum(P.comb(n, k) for k in range(n + 1)) == 2 ** n
    assert P.comb(82, 5) == 27_285_336 and P.comb(82, 5) - P.comb(79, 5) == 3 * P.comb(79, 4) + 3 * P.comb(79, 3) + P.comb(79, 2)


def test_average_portfolio_variance_and_mean_spread_are_exact_by_enumeration():
    rng = np.random.default_rng(0)
    n = 9
    a = rng.normal(size=(n, n))
    cov = (a @ a.T / n).tolist()
    mu = rng.normal(0, 0.01, n).tolist()
    avg_var = np.mean(np.diag(cov))
    avg_cov = np.array(cov)[~np.eye(n, dtype=bool)].mean()
    for k in (2, 3, 5):
        st = [P.ew_stats(c, mu, cov) for c in itertools.combinations(range(n), k)]
        assert abs(np.mean([s["var_w"] for s in st]) - P.expected_ew_variance(k, n, avg_var, avg_cov)) < 1e-12
        assert abs(np.var([s["mean_w"] for s in st]) - P.mean_spread(k, n, np.var(mu))) < 1e-15


def test_tree_stats_on_a_hand_example():
    leaves = [{"p": 0.5, "r": [0.02, 0.0]}, {"p": 0.3, "r": [-0.01, 0.01]}, {"p": 0.2, "r": [0.04, -0.02]}]
    t = P.tree_stats([0], leaves)
    assert abs(t["ev"] - 0.015) < 1e-15 and abs(t["sd"] ** 2 - (0.5 * 0.0004 + 0.3 * 0.0001 + 0.2 * 0.0016 - 0.015 ** 2)) < 1e-15
    assert t["worst_leaf"] == 1 and P.tree_stats([0, 1], leaves)["leaf_r"] == [0.01, 0.0, 0.01]


def test_scenario_tree_probabilities_are_consistent():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    L = m["tree"]["leaves"]
    assert abs(sum(l["p"] for l in L) - 1) < 1e-12 and sum(l["weeks"] for l in L) == m["universe"]["weeks"]
    for l in L:
        assert abs(l["p1"] * l["p2"] * l["p3"] - l["p"]) < 1e-12


def test_excel_matches_python():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    wb = load_workbook(ROOT / "excel" / "79_Esqueleto_Carteras.xlsx", data_only=True)
    assert wb["Conteos"]["B12"].value == P.comb(m["universe"]["stocks"], 5)
    assert abs(wb["Arbol"]["G18"].value - 1) < 1e-9
    assert abs(wb["Escenarios"]["C18"].value - m["decision"]["Best historical Sharpe"]["ev_week"]) < 1e-12
    assert wb["Escenarios"]["C23"].value == m["choice_ev"] and wb["Escenarios"]["C24"].value == m["choice_maximin"]


def test_readme_numbers_match_metrics():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    readme = (ROOT / "README.md").read_text()
    d = {x["k"]: x for x in m["diversification"]}
    for s in (f"{int(m['counts']['k5']):,}", f"{m['cloud5']['avg_single_vol'] * 100:.1f}%", f"{d[5]['avg_vol'] * 100:.1f}%", f"{d[m['universe']['stocks']]['avg_vol'] * 100:.1f}%",
              f"{m['decision']['Colombia + LatAm fintech']['worst_week'] * 100:.2f}%"):
        assert s in readme, s
