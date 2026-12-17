"""Count the portfolios, describe their returns, build the 3-stage scenario tree and choose between candidate portfolios."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portfolio as P  # noqa: E402
from data import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
S1 = ["Rates fall", "Rates flat", "Rates rise"]
S2 = ["Oil down", "Oil up"]
S3 = ["Dollar weakens", "Dollar strengthens"]
LATAM = ["EC", "CIB", "AVAL", "NU", "MELI"]


def tree(r, f):
    q1, q2 = f.d_us10y.quantile([1 / 3, 2 / 3])
    s1 = np.where(f.d_us10y <= q1, 0, np.where(f.d_us10y <= q2, 1, 2))
    s2 = (f.oil > 0).astype(int).to_numpy()
    s3 = (f.dollar > 0).astype(int).to_numpy()
    R = r.to_numpy()
    n = len(r)
    nodes, leaves = [], []
    for a in range(3):
        ma = s1 == a
        for b in range(2):
            mb = ma & (s2 == b)
            for c in range(2):
                mc = mb & (s3 == c)
                leaves.append({"path": [a, b, c], "name": f"{S1[a]} · {S2[b]} · {S3[c]}", "weeks": int(mc.sum()), "p": mc.sum() / n,
                               "p1": ma.sum() / n, "p2": mb.sum() / ma.sum(), "p3": mc.sum() / mb.sum() if mb.sum() else 0.0,
                               "r": R[mc].mean(axis=0).tolist()})
    return leaves, {"q1": float(q1), "q2": float(q2)}


def main(n_mc=60_000, seed=7):
    r, f, cur, info = load()
    r = r.fillna(0.0)
    tick = list(r.columns)
    N = len(tick)
    mu = r.mean().to_numpy()
    cov = r.cov().to_numpy()
    leaves, cut = tree(r, f)
    rng = np.random.default_rng(seed)

    # Counting
    counts = [{"k": k, "comb": str(P.comb(N, k)), "perm": str(P.perm(N, k))} for k in range(1, N + 1)]
    # Exact enumeration for k = 2 and 3, sampling for larger k
    avg_var = float(np.mean(np.diag(cov)))
    off = cov[~np.eye(N, dtype=bool)]
    avg_cov = float(off.mean())
    sig2 = float(mu.var())
    div = []
    for k in (1, 2, 3, 4, 5, 8, 10, 15, 20, 30, 40, 60, N):
        if k <= 3:
            combos = list(itertools.combinations(range(N), k))
        else:
            combos = [tuple(sorted(rng.choice(N, k, replace=False))) for _ in range(4000 if k < N else 1)]
        st = [P.ew_stats(c, mu, cov) for c in combos]
        div.append({"k": k, "n_portfolios": str(P.comb(N, k)), "enumerated": k <= 3, "sampled": len(combos),
                    "avg_var_w": float(np.mean([s["var_w"] for s in st])), "formula_var_w": P.expected_ew_variance(k, N, avg_var, avg_cov),
                    "spread_mean_w": float(np.var([s["mean_w"] for s in st])), "formula_spread": P.mean_spread(k, N, sig2),
                    "avg_vol": float(np.mean([s["vol"] for s in st]))})
    # 5-stock portfolios: return-risk cloud and scenario outcomes
    k = 5
    samp = [tuple(sorted(rng.choice(N, k, replace=False))) for _ in range(n_mc)]
    cloud = []
    for c in samp:
        s = P.ew_stats(c, mu, cov)
        t = P.tree_stats(c, leaves)
        cloud.append([s["er"], s["vol"], t["ev"] * 52, t["worst"] * 52])
    cloud = np.array(cloud)
    sharpe = cloud[:, 0] / cloud[:, 1]
    best = samp[int(np.argmax(sharpe))]
    minvol = samp[int(np.argmin(cloud[:, 1]))]
    latam = tuple(sorted(tick.index(t) for t in LATAM if t in tick))
    cand = {"Best historical Sharpe": best, "Lowest volatility": minvol, "Colombia + LatAm fintech": latam}
    decision = {}
    for name, c in cand.items():
        s, t = P.ew_stats(c, mu, cov), P.tree_stats(c, leaves)
        decision[name] = {"stocks": [tick[i] for i in c], "er": s["er"], "vol": s["vol"], "ev_week": t["ev"], "sd_week": t["sd"], "worst_week": t["worst"],
                          "worst_leaf": leaves[t["worst_leaf"]]["name"], "leaf_r": t["leaf_r"]}
    choice_ev = max(decision, key=lambda k: decision[k]["ev_week"])
    choice_maximin = max(decision, key=lambda k: decision[k]["worst_week"])
    # Single stocks
    single = [{"t": t, "er": float(mu[i] * 52), "vol": float(np.sqrt(cov[i][i] * 52)), "currency": cur.get(t), "name": (info.get(t) or {}).get("name"),
               "sector": (info.get(t) or {}).get("sector"), "country": (info.get(t) or {}).get("country")} for i, t in enumerate(tick)]
    us = [i for i, t in enumerate(tick) if (info.get(t) or {}).get("country") == "United States"]
    metrics = {
        "universe": {"stocks": N, "weeks": len(r), "first": str(r.index[0].date()), "last": str(r.index[-1].date()), "us_listed_us_companies": len(us), "dropped": 85 - N},
        "counts": {"k5": str(P.comb(N, 5)), "k10": str(P.comb(N, 10)), "max_k": int(max(range(N + 1), key=lambda k: P.comb(N, k))), "max_comb": str(max(P.comb(N, k) for k in range(N + 1))),
                   "perm5": str(P.perm(N, 5)), "all_subsets": str(2 ** N - 1)},
        "diversification": div, "avg_var_w": avg_var, "avg_cov_w": avg_cov, "sigma2_mu_w": sig2,
        "cloud5": {"n": n_mc, "er_p5": float(np.percentile(cloud[:, 0], 5)), "er_p50": float(np.percentile(cloud[:, 0], 50)), "er_p95": float(np.percentile(cloud[:, 0], 95)),
                   "vol_p50": float(np.percentile(cloud[:, 1], 50)), "share_negative_worst": float((cloud[:, 3] < 0).mean()), "avg_single_vol": float(np.mean([s["vol"] for s in single]))},
        "tree": {"cut_bp": [cut["q1"] * 100, cut["q2"] * 100], "leaves": [{k: v for k, v in l.items() if k != "r"} for l in leaves]},
        "decision": decision, "choice_ev": choice_ev, "choice_maximin": choice_maximin,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    pick = rng.choice(n_mc, 6000, replace=False)
    (OUT / "chart_data.json").write_text(json.dumps({"cloud": cloud[pick].round(5).tolist(), "single": single}))
    app = {"tick": tick, "names": [s["name"] for s in single], "mu": mu.tolist(), "cov": cov.tolist(), "leaves": [{"name": l["name"], "p": l["p"], "weeks": l["weeks"], "r": l["r"], "path": l["path"]} for l in leaves],
           "cand": {k: [tick[i] for i in v] for k, v in cand.items()}, "cloud": cloud[pick[:3000], :2].round(4).tolist()}
    (OUT / "app_data.json").write_text(json.dumps(app))
    par = {"counts": [[n, k, str(P.comb(n, k)), str(P.perm(n, k))] for n in (5, 20, N) for k in range(0, n + 1, max(1, n // 10))],
           "ports": [{"idx": list(map(int, c)), **P.ew_stats(c, mu, cov), **P.tree_stats(c, leaves)} for c in samp[:50] + list(cand.values())]}
    (OUT / "parity.json").write_text(json.dumps(par))
    print(json.dumps({k: metrics[k] for k in ("universe", "counts", "cloud5", "choice_ev", "choice_maximin")}, indent=1))
    for d in div:
        print(d["k"], round(d["avg_vol"], 4), round(d["avg_var_w"], 7), round(d["formula_var_w"], 7), d["spread_mean_w"], d["formula_spread"])
    for l in leaves:
        print(l["name"], l["weeks"], round(l["p"], 3))
    print(json.dumps({k: {a: b for a, b in v.items() if a != "leaf_r"} for k, v in decision.items()}, indent=1))


def build_app():
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    html = html.replace("/*PORT_JS*/", (ROOT / "app" / "portfolio.js").read_text(encoding="utf-8")).replace("/*DATA*/null", (OUT / "app_data.json").read_text())
    (OUT / "portfolio_combinatorics.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
    if (ROOT / "app" / "index.html").exists():
        build_app()
