# agent.py
import os, json, anthropic
from dotenv import load_dotenv
load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-5"   # use any current Claude model name

SYSTEM = """You are a disciplined crypto trading analyst.
You receive market cap, volume, indicators and breakout checks for one Binance coin.
Be skeptical: reject fake breakouts, low-quality volume, and overextended moves.
Only give a trade when several factors agree. If unsure, answer NO TRADE.
Reply with JSON only, in this exact shape:
{"signal": "LONG|SHORT|NO TRADE", "confidence": 0-100,
 "entry": number, "stop_loss": number, "take_profit": number,
 "risk_reward": number, "reasoning": "3 short sentences"}"""

def analyze_coin(symbol, fundamentals, tech, breakout):
    payload = {"symbol": symbol, "fundamentals": fundamentals,
               "technicals": tech, "breakout": breakout}
    msg = client.messages.create(
        model=MODEL, max_tokens=500, system=SYSTEM,
        messages=[{"role": "user", "content": json.dumps(payload)}])
    text = msg.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(text)
    except Exception:
        return {"signal": "NO TRADE", "confidence": 0, "reasoning": "parse error"}
