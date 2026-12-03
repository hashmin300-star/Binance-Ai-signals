# app.py
import streamlit as st, pandas as pd, plotly.graph_objects as go
from config import *
from data import get_universe, get_candles, get_market_caps
from indicators import add_indicators, breakout_check, summarize
from agent import analyze_coin

st.set_page_config(page_title="Binance AI Signals", layout="wide")
st.title("Binance AI Trading Signals")
st.caption("Signals only. Not financial advice. Always use a stop loss.")

@st.cache_data(ttl=900)
def run_scan():
    caps = get_market_caps()
    uni = get_universe()
    shortlist = []
    for _, row in uni.iterrows():
        base = row["base"]
        info = caps.get(base)
        if not info or (info["market_cap"] or 0) < MIN_MARKET_CAP_USD:
            continue
        try:
            df = add_indicators(get_candles(row["symbol"]))
            bo = breakout_check(df)
        except Exception:
            continue
        if bo["score"] >= 4:
            shortlist.append((row["symbol"], info, summarize(df), bo, df))
    shortlist.sort(key=lambda x: x[3]["score"], reverse=True)
    results = []
    for sym, info, tech, bo, df in shortlist[:MAX_COINS_TO_AI]:
        ai = analyze_coin(sym, info, tech, bo)
        results.append({"symbol": sym, "info": info, "tech": tech,
                        "bo": bo, "ai": ai, "df": df})
    return results

if st.button("Rescan now"):
    st.cache_data.clear()

with st.spinner("Scanning Binance and asking the AI analyst..."):
    results = run_scan()

trades = [r for r in results if r["ai"].get("signal") in ("LONG", "SHORT")]
trades.sort(key=lambda r: r["ai"].get("confidence", 0), reverse=True)

st.subheader(f"{len(trades)} trade signals from {len(results)} shortlisted coins")
table = pd.DataFrame([{
    "Coin": r["symbol"], "Signal": r["ai"]["signal"],
    "Confidence": r["ai"]["confidence"], "Entry": r["ai"].get("entry"),
    "Stop": r["ai"].get("stop_loss"), "Target": r["ai"].get("take_profit"),
    "R:R": r["ai"].get("risk_reward")} for r in trades])
st.dataframe(table, use_container_width=True)

for r in trades:
    with st.expander(f"{r['symbol']} - {r['ai']['signal']} ({r['ai']['confidence']}%)"):
        st.write(r["ai"]["reasoning"])
        st.json({"market_cap": r["info"]["market_cap"], "breakout": r["bo"]["checks"]})
        d = r["df"].tail(120)
        fig = go.Figure(go.Candlestick(x=d.t, open=d.open, high=d.high, low=d.low, close=d.close))
        fig.add_hline(y=r["bo"]["level"], line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)
