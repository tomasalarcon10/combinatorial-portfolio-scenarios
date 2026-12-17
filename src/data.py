"""Weekly USD returns for the 85-stock universe and the three macro proxies."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MACRO = {"^TNX": "us10y", "CL=F": "oil", "DX-Y.NYB": "dollar"}
MIN_WEEKS = 130


def load():
    px = pd.read_csv(RAW / "weekly_close.csv", index_col=0, parse_dates=True)
    cur = json.loads((RAW / "currency.json").read_text())
    fx = pd.read_csv(RAW / "weekly_fx_to_usd.csv", index_col=0, parse_dates=True)
    info = json.loads((RAW / "info.json").read_text()) if (RAW / "info.json").exists() else {}
    macro = px[list(MACRO)].rename(columns=MACRO).ffill()
    stocks = px.drop(columns=list(MACRO))
    usd = {}
    for t in stocks:
        c = cur.get(t) or "USD"
        s = stocks[t]
        if c != "USD":
            col = f"{c}USD=X"
            if col not in fx:
                continue
            f = fx[col].reindex(s.index).ffill()
            if c == "GBp":  # pence
                f = f / 100
            s = s * f
        usd[t] = s
    usd = pd.DataFrame(usd).ffill(limit=2)
    r = np.log(usd).diff()
    r = r.iloc[1:]
    keep = [t for t in r if r[t].notna().sum() >= MIN_WEEKS]
    r = r[keep].dropna(how="all")
    f = pd.DataFrame({"d_us10y": macro.us10y.diff(), "oil": np.log(macro.oil).diff(), "dollar": np.log(macro.dollar).diff()}).reindex(r.index)
    ok = f.notna().all(axis=1) & (r.notna().mean(axis=1) > 0.9)
    return r[ok], f[ok], cur, info
