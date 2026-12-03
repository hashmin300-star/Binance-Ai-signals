# indicators.py
import pandas as pd, numpy as np
import ta

def add_indicators(df):
    df["rsi"] = ta.momentum.RSIIndicator(df.close, 14).rsi()
    df["ema20"] = ta.trend.EMAIndicator(df.close, 20).ema_indicator()
    df["ema50"] = ta.trend.EMAIndicator(df.close, 50).ema_indicator()
    df["ema200"] = ta.trend.EMAIndicator(df.close, 200).ema_indicator()
    macd = ta.trend.MACD(df.close)
    df["macd_hist"] = macd.macd_diff()
    df["atr"] = ta.volatility.AverageTrueRange(df.high, df.low, df.close, 14).average_true_range()
    bb = ta.volatility.BollingerBands(df.close, 20, 2)
    df["bb_high"] = bb.bollinger_hband()
    df["bb_low"] = bb.bollinger_lband()
    df["vol_ma20"] = df.volume.rolling(20).mean()
    return df

def breakout_check(df, lookback=48):
    """Look for a close above the highest high of the previous N candles."""
    last = df.iloc[-2]          # last fully closed candle
    prev_high = df.high.iloc[-2 - lookback:-2].max()
    broke = last.close > prev_high
    vol_ok = last.volume >= 1.5 * last.vol_ma20
    body = abs(last.close - last.open)
    upper_wick = last.high - max(last.close, last.open)
    wick_ok = upper_wick <= body          # no long rejection wick
    holding = df.iloc[-1].close > prev_high   # current price still above level
    trend_ok = last.close > last.ema50 > last.ema200
    rsi_ok = 50 < last.rsi < 78           # momentum but not extremely overbought
    checks = {"broke_level": bool(broke), "volume_confirmed": bool(vol_ok),
              "no_long_wick": bool(wick_ok), "holding_above": bool(holding),
              "trend_aligned": bool(trend_ok), "rsi_ok": bool(rsi_ok)}
    score = sum(checks.values())
    return {"level": float(prev_high), "score": score, "checks": checks,
            "fake_risk": score < 5}

def summarize(df):
    d = df.iloc[-2]
    return {"price": float(df.iloc[-1].close), "rsi": float(d.rsi),
            "ema20": float(d.ema20), "ema50": float(d.ema50),
            "ema200": float(d.ema200), "macd_hist": float(d.macd_hist),
            "atr": float(d.atr), "vol_vs_avg": float(d.volume / d.vol_ma20)}
