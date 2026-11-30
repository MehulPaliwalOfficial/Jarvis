import yfinance as yf
import numpy as np

print("💹 Jarvis Omega Engine Activated (Level 3 Quant System)")

# =========================
# 🧠 MEMORY
# =========================
last_symbols = []


# =========================
# 🔍 SYMBOL NORMALIZATION
# =========================
def normalize(name):
    name = name.lower()

    mapping = {
        "reliance": "RELIANCE.NS",
        "tcs": "TCS.NS",
        "infosys": "INFY.NS",
        "hdfc": "HDFCBANK.NS",
        "icici": "ICICIBANK.NS",
    }

    return mapping.get(name, name.upper())


# =========================
# 📊 FETCH DATA
# =========================
def fetch(symbol):
    try:
        data = yf.Ticker(symbol).history(period="6mo")
        return data if not data.empty else None
    except:
        return None


# =========================
# 🧠 FACTOR ENGINE
# =========================
def factors(close):
    returns = close.pct_change().dropna()

    trend = close.iloc[-1] - close.iloc[-30]
    momentum = returns.tail(10).mean()
    volatility = returns.std()

    ma20 = close.rolling(20).mean().iloc[-1]
    deviation = (close.iloc[-1] - ma20) / ma20

    peak = close.max()
    drawdown = (peak - close.iloc[-1]) / peak

    return trend, momentum, volatility, deviation, drawdown


# =========================
# 🧠 SCORING MODEL (0–100)
# =========================
def score_model(trend, momentum, volatility, deviation, drawdown):
    score = 0

    # Trend
    if trend > 0:
        score += 20

    # Momentum
    if momentum > 0:
        score += 20

    # Low volatility preferred
    if volatility < 0.025:
        score += 20
    elif volatility < 0.05:
        score += 10

    # Mean positioning
    if abs(deviation) < 0.05:
        score += 20

    # Drawdown protection
    if drawdown < 0.2:
        score += 20

    return score


# =========================
# 🧠 RISK CLASSIFICATION
# =========================
def risk_label(volatility):
    if volatility < 0.02:
        return "Low Risk"
    elif volatility < 0.05:
        return "Moderate Risk"
    else:
        return "High Risk"


# =========================
# 🧠 ANALYZE STOCK
# =========================
def analyze(symbol):
    global last_symbols

    symbol = normalize(symbol)
    data = fetch(symbol)

    if data is None:
        return "Sir, data unavailable."

    close = data["Close"]

    trend, momentum, volatility, deviation, drawdown = factors(close)
    score = score_model(trend, momentum, volatility, deviation, drawdown)

    risk = risk_label(volatility)

    last_symbols = [symbol]

    return (
        f"Sir, analysis for {symbol}:\n"
        f"Alpha Score: {score}/100\n"
        f"Trend: {'Positive' if trend > 0 else 'Negative'}\n"
        f"Momentum: {'Strong' if momentum > 0 else 'Weak'}\n"
        f"Risk Level: {risk}\n"
        f"Drawdown: {round(drawdown*100,2)}%\n"
    )


# =========================
# 🧠 PORTFOLIO RANKING
# =========================
def rank_stocks(symbols):
    global last_symbols

    results = []

    for s in symbols:
        sym = normalize(s)
        data = fetch(sym)

        if data is None:
            continue

        close = data["Close"]

        trend, momentum, volatility, deviation, drawdown = factors(close)
        score = score_model(trend, momentum, volatility, deviation, drawdown)

        results.append((sym, score))

    results.sort(key=lambda x: x[1], reverse=True)
    last_symbols = [r[0] for r in results]

    output = ["Sir, here is the ranking:"]

    for i, (sym, sc) in enumerate(results, 1):
        output.append(f"{i}. {sym} → Score: {sc}")

    return output


# =========================
# 🧠 CAPITAL ALLOCATION
# =========================
def allocate():
    if not last_symbols:
        return "Sir, no portfolio context available."

    weight = round(100 / len(last_symbols), 2)

    return [
        f"{sym} → Allocate ~{weight}% capital"
        for sym in last_symbols
    ]


# =========================
# 🧠 COMMAND HANDLER
# =========================
def handle_market(cmd):
    cmd = cmd.lower()

    if "analyze" in cmd:
        symbol = cmd.replace("analyze", "").strip()
        return analyze(symbol)

    elif "rank" in cmd:
        parts = cmd.replace("rank", "").strip().split()
        return rank_stocks(parts)

    elif "allocate" in cmd:
        return allocate()

    else:
        return "Sir, market command not recognized."