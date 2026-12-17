"""Counting, equal-weight portfolio statistics and discrete scenario trees. Mirrored in app/portfolio.js."""
from __future__ import annotations

import math

WEEKS = 52


def comb(n: int, k: int) -> int:
    return math.comb(n, k)


def perm(n: int, k: int) -> int:
    return math.perm(n, k)


def ew_stats(idx, mu, cov):
    """Equal-weight portfolio of the stocks in idx: weekly mean and variance, then annualized mean and volatility."""
    k = len(idx)
    m = sum(mu[i] for i in idx) / k
    v = 0.0
    for i in idx:
        for j in idx:
            v += cov[i][j]
    v /= k * k
    return {"mean_w": m, "var_w": v, "er": m * WEEKS, "vol": math.sqrt(max(v, 0.0) * WEEKS)}


def tree_stats(idx, leaves):
    """leaves: list of {"p": probability, "r": [mean weekly return of each stock in that scenario]}."""
    k = len(idx)
    rs = [sum(l["r"][i] for i in idx) / k for l in leaves]
    ev = sum(l["p"] * r for l, r in zip(leaves, rs))
    var = sum(l["p"] * (r - ev) ** 2 for l, r in zip(leaves, rs))
    worst = min(range(len(rs)), key=lambda j: (rs[j], j))
    return {"leaf_r": rs, "ev": ev, "sd": math.sqrt(var), "worst": rs[worst], "worst_leaf": worst}


def expected_ew_variance(k, n, avg_var, avg_cov):
    """Average variance of an equal-weight portfolio of k stocks drawn without replacement from n: exact."""
    return avg_var / k + (1 - 1 / k) * avg_cov


def mean_spread(k, n, sigma2_mu):
    """Variance, across all k-stock portfolios, of the portfolio's mean return (finite population correction)."""
    return sigma2_mu / k * (n - k) / (n - 1)
