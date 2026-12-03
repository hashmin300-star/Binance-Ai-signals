# data.py
import requests, pandas as pd
from config import *

BINANCE = "https://api.binance.com"
GECKO = "https://api.coingecko.com/api/v3"

def get_universe():
    t = requests.get(f"{BINANCE}/api/v3/ticker/24hr").json()
    df = pd.DataFrame(t)
    df = df[df.symbol.str.endswith("USDT")]
    df["quoteVolume"] = df.quoteVolume.astype(float)
    df["base"] = df.symbol.str.replace("USDT", "", regex=False)
    bad = df.base.str.endswith(("UP", "DOWN")) | df.base.isin(STABLES)
    df = df[~bad & (df.quoteVolume >= MIN_VOLUME_USD)]
    return df.sort_values("quoteVolume", ascending=False)

def get_candles(symbol, interval=TIMEFRAME, limit=CANDLES):
    r = requests.get(f"{BINANCE}/api/v3/klines",
        params={"symbol": symbol, "interval": interval, "limit": limit}).json()
    cols = ["t","open","high","low","close","volume","ct","qv","n","tb","tq","i"]
    df = pd.DataFrame(r, columns=cols)
    for c in ["open","high","low","close","volume"]:
        df[c] = df[c].astype(float)
    df["t"] = pd.to_datetime(df.t, unit="ms")
    return df

def get_market_caps():
    out = {}
    for page in (1, 2, 3):
        r = requests.get(f"{GECKO}/coins/markets", params={
            "vs_currency": "usd", "order": "market_cap_desc",
            "per_page": 250, "page": page}).json()
        for c in r:
            out[c["symbol"].upper()] = {
                "market_cap": c["market_cap"], "rank": c["market_cap_rank"],
                "supply": c["circulating_supply"], "name": c["name"]}
    return out
