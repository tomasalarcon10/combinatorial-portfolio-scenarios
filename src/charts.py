"""README charts: PNG (kaleido) and interactive HTML."""
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "charts"
INK, MUTED, GRID = "#1F2430", "#5B6475", "#E3E7EE"
TEAL, ORANGE, RED, LIGHT = "#00798C", "#D9822B", "#B3412E", "#7FB8C2"


def style(fig, title, subtitle=None, h=520, w=1000):
    t = f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{MUTED}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(title=dict(text=t, x=0.01, xanchor="left", y=0.96), font=dict(family="Calibri, Carlito, Arial", size=14, color=INK),
                      paper_bgcolor="white", plot_bgcolor="white", height=h, width=w, margin=dict(l=70, r=30, t=100, b=60))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor="#9AA3B2", linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor="#9AA3B2", linecolor=GRID)
    return fig


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(OUT / f"{name}.png", scale=2)


def counts(m):
    from math import comb
    N = m["universe"]["stocks"]
    ks = list(range(0, N + 1))
    fig = go.Figure(go.Bar(x=ks, y=[float(comb(N, k)) for k in ks], marker_color=[ORANGE if k in (5, 10) else TEAL for k in ks]))
    fig.update_yaxes(type="log", title="Number of equal-weight portfolios C(n, k)", exponentformat="power")
    fig.update_xaxes(title=f"k = stocks chosen out of n = {N}")
    for k in (5, 10, N // 2):
        fig.add_annotation(x=k, y=np.log10(float(comb(N, k))), text=f"k={k}: {comb(N, k):.2e}", showarrow=True, arrowhead=0, ay=-35)
    style(fig, f"{int(m['counts']['k5']):,} ways to pick 5 stocks out of {N}; {float(m['counts']['max_comb']):.1e} at k = {N // 2}",
          "Order does not matter in an equal-weight portfolio, so the count is a combination, not a permutation", h=480)
    save(fig, "portfolio_counts")


def diversification(m):
    d = m["diversification"]
    k = [x["k"] for x in d]
    kk = np.arange(1, m["universe"]["stocks"] + 1)
    f = np.sqrt((m["avg_var_w"] / kk + (1 - 1 / kk) * m["avg_cov_w"]) * 52) * 100
    fig = go.Figure([go.Scatter(x=kk, y=f, mode="lines", line=dict(color=TEAL, width=2.6), name="Exact formula: σ²/k + (1 − 1/k)·cov"),
                     go.Scatter(x=k, y=[x["avg_vol"] * 100 for x in d], mode="markers", marker=dict(size=9, color=ORANGE), name="Average over enumerated or sampled portfolios"),
                     go.Scatter(x=[kk[0], kk[-1]], y=[np.sqrt(m["avg_cov_w"] * 52) * 100] * 2, mode="lines", line=dict(color=MUTED, dash="dot"), name="Floor: the average covariance")])
    fig.update_xaxes(type="log", title="Stocks in the equal-weight portfolio (k)"); fig.update_yaxes(title="Volatility (% per year)", range=[0, 36])
    fig.update_layout(legend=dict(x=0.45, y=0.95))
    dd = {x["k"]: x["avg_vol"] * 100 for x in d}
    style(fig, f"Diversification: from {dd[1]:.1f}% for one stock to {dd[5]:.1f}% with five; the floor is what the stocks share",
          "Points are averages over all 2- and 3-stock portfolios and 4,000 random ones for larger k (volatility of the average variance)", h=480)
    save(fig, "diversification")


def cloud(m):
    c = json.loads((ROOT / "outputs" / "chart_data.json").read_text())
    a = np.array(c["cloud"])
    fig = go.Figure([go.Scatter(x=a[:, 1] * 100, y=a[:, 0] * 100, mode="markers", marker=dict(size=4, color=a[:, 3] * 100 / 52, colorscale=[[0, RED], [0.5, "#E8C9A9"], [1, TEAL]],
                                colorbar=dict(title="Worst scenario<br>(% per week)"), opacity=0.6), name="Random 5-stock portfolios"),
                     go.Scatter(x=[s["vol"] * 100 for s in c["single"]], y=[s["er"] * 100 for s in c["single"]], mode="markers", marker=dict(size=7, color=INK, symbol="diamond"),
                                text=[s["t"] for s in c["single"]], name="Single stocks")])
    for name, d in m["decision"].items():
        fig.add_trace(go.Scatter(x=[d["vol"] * 100], y=[d["er"] * 100], mode="markers+text", marker=dict(size=14, color=ORANGE, line=dict(color="white", width=2)),
                                 text=[name], textposition="top center", showlegend=False))
    fig.update_xaxes(title="Volatility (% per year)", range=[0, 80]); fig.update_yaxes(title="Expected return (% per year, historical mean)")
    fig.update_layout(legend=dict(x=0.62, y=0.05))
    style(fig, "Five stocks are enough to cut most of the single-stock risk", f"{m['cloud5']['n']:,} random equal-weight 5-stock portfolios (6,000 shown) and the 82 stocks alone", h=560)
    save(fig, "return_vs_volatility")


def decision(m):
    leaves = [l["name"] for l in m["tree"]["leaves"]]
    p = [l["p"] for l in m["tree"]["leaves"]]
    fig = go.Figure()
    for (name, d), col in zip(m["decision"].items(), [TEAL, LIGHT, ORANGE]):
        fig.add_trace(go.Bar(y=[f"{n} (p={q:.3f})" for n, q in zip(leaves, p)], x=[r * 100 for r in d["leaf_r"]], orientation="h", name=f"{name}: E = {d['ev_week'] * 100:.2f}%/wk, worst {d['worst_week'] * 100:.2f}%", marker_color=col))
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.12), margin=dict(l=330, b=130))
    fig.update_yaxes(autorange="reversed"); fig.update_xaxes(title="Mean weekly return in the scenario (%)")
    style(fig, f"Expected value picks “{m['choice_ev']}”; the worst case picks “{m['choice_maximin']}”",
          "Three candidate portfolios across the 12 leaves of the rates → oil → dollar tree", h=720, w=1100)
    save(fig, "scenario_decision")


def cloud3d():
    c = json.loads((ROOT / "outputs" / "chart_data.json").read_text())
    a = np.array(c["cloud"])[:4000]
    fig = go.Figure(go.Scatter3d(x=a[:, 1] * 100, y=a[:, 0] * 100, z=a[:, 3] / 52 * 100, mode="markers",
                                 marker=dict(size=2.4, color=a[:, 2] / 52 * 100, colorscale=[[0, "#F3F4F7"], [0.5, LIGHT], [1, TEAL]], colorbar=dict(title="Tree E[R]<br>% per week", len=0.6), opacity=0.7)))
    fig.update_layout(scene=dict(xaxis_title="Volatility (% yr)", yaxis_title="Expected return (% yr)", zaxis_title="Worst scenario (% per week)", camera=dict(eye=dict(x=1.6, y=-1.6, z=0.7))),
                      margin=dict(l=20, r=20, t=100, b=20))
    style(fig, "Return, risk and the worst macro scenario for 4,000 portfolios", "High historical return does not protect against the worst branch of the tree", h=700)
    save(fig, "portfolios_3d")


if __name__ == "__main__":
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    counts(m); diversification(m); cloud(m); decision(m); cloud3d()
