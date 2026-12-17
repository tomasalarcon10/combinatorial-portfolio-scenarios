"""Download three years of weekly prices for the 85-stock universe, three macro proxies and the FX rates to USD (yfinance, no key)."""
import json
from pathlib import Path

import pandas as pd
import yfinance as yf

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
UNIVERSE = ["AAPL", "NVDA", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "BRK-A", "JPM", "V", "XOM", "MA", "PFE", "DIS", "GE", "KO", "CVX", "C", "AXP", "WFC", "GS", "MS",
            "BAC", "IBM", "NFLX", "INTC", "ORCL", "PLTR", "MELI", "PBR", "NU", "AMX", "EC", "CIB", "AVAL", "SAP", "AZN", "NVS", "SHEL", "TTE", "BP", "HSBC", "SAN",
            "BBVA", "SIE.DE", "ALV.DE", "AIR.PA", "OR.PA", "ITX.MC", "SPOT", "RACE", "2222.SR", "IHC.AE", "1180.SR", "EMIRATESNBD.AE", "FAB.AE", "QNBK.QA", "2010.SR",
            "7010.SR", "EAND.AE", "2082.SR", "EMAAR.AE", "TSM", "005930.KS", "BABA", "PDD", "TM", "SONY", "9984.T", "MUFG", "1398.HK", "0857.HK", "RELIANCE.NS",
            "TCS.NS", "D05.SI", "BHP", "CBA.AX", "VALE", "ASML", "MC.PA", "NVO", "1120.SR", "0700.HK", "000660.KS", "HDB"]
MACRO = {"^TNX": "us10y", "CL=F": "oil", "DX-Y.NYB": "dollar"}
START, END = "2023-12-11", "2026-12-14"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    px = yf.download(UNIVERSE + list(MACRO), start=START, end=END, interval="1wk", auto_adjust=True, progress=False)["Close"]
    px.to_csv(RAW / "weekly_close.csv")
    cur = {}
    for t in UNIVERSE:
        try:
            cur[t] = yf.Ticker(t).fast_info["currency"]
        except Exception:
            cur[t] = None
    (RAW / "currency.json").write_text(json.dumps(cur, indent=1))
    fx_codes = sorted({c for c in cur.values() if c and c != "USD"})
    fx = yf.download([f"{c}USD=X" for c in fx_codes], start=START, end=END, interval="1wk", auto_adjust=True, progress=False)["Close"]
    fx.to_csv(RAW / "weekly_fx_to_usd.csv")
    info = {}
    for t in UNIVERSE:
        try:
            i = yf.Ticker(t).info
            info[t] = {"name": i.get("shortName"), "sector": i.get("sector"), "country": i.get("country")}
        except Exception:
            info[t] = {}
    (RAW / "info.json").write_text(json.dumps(info, indent=1))
    print(f"saved {px.shape[1]} series x {px.shape[0]} weeks, FX for {fx_codes}")


if __name__ == "__main__":
    main()
