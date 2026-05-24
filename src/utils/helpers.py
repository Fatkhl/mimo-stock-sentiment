"""
Utility functions for the Stock Sentiment Analyzer.
"""

import re
from typing import List, Dict, Tuple
from datetime import datetime, timedelta


# Well-known stock tickers
KNOWN_TICKERS = {
    "AAPL", "TSLA", "GOOGL", "AMZN", "MSFT", "NVDA", "META",
    "JPM", "V", "JNJ", "WMT", "PG", "UNH", "HD", "BAC",
    "XOM", "CVX", "PFE", "KO", "PEP", "COST", "AVGO", "CRM",
    "NFLX", "DIS", "PYPL", "INTC", "AMD", "QCOM", "TXN",
}


def extract_tickers(text: str) -> List[str]:
    """Extract stock tickers from freeform text."""
    # Match uppercase 1-5 letter sequences that look like tickers
    words = re.findall(r'\b[A-Z]{1,5}\b', text)
    return [w for w in words if w in KNOWN_TICKERS]


def sentiment_to_numeric(score_str: str) -> float:
    """Convert a sentiment string to a numeric score."""
    mapping = {
        "very_bearish": -2, "bearish": -1, "neutral": 0,
        "bullish": 1, "very_bullish": 2,
        "VERY_BEARISH": -2, "BEARISH": -1, "NEUTRAL": 0,
        "BULLISH": 1, "VERY_BULLISH": 2,
    }
    return mapping.get(score_str.lower().replace(" ", "_"), 0)


def compute_aggregate_score(scores: List[float]) -> float:
    """Compute an aggregate sentiment score from -100 to +100."""
    if not scores:
        return 0.0
    avg = sum(scores) / len(scores)
    return round(avg * 25, 1)  # Scale -2..+2 to -50..+50, then normalize


def recommendation_from_score(score: float) -> str:
    """Convert numeric sentiment to BUY/SELL/HOLD."""
    if score > 20:
        return "BUY"
    elif score < -20:
        return "SELL"
    return "HOLD"


def risk_level_from_score(score: float, confidence: float) -> str:
    """Determine risk level from sentiment score and confidence."""
    abs_score = abs(score)
    if abs_score > 50 and confidence > 70:
        return "high"
    elif abs_score < 20 or confidence < 40:
        return "low"
    return "medium"


def format_portfolio_summary(stock_scores: Dict[str, Dict]) -> str:
    """Format a portfolio summary from stock scores."""
    lines = ["📊 Portfolio Sentiment Summary", "=" * 40]
    for ticker, data in stock_scores.items():
        rec = data.get("recommendation", "HOLD")
        score = data.get("sentiment_score", 0)
        emoji = "🟢" if rec == "BUY" else "🔴" if rec == "SELL" else "🟡"
        lines.append(f"{emoji} {ticker}: {rec} (Score: {score}, Confidence: {data.get('confidence', 0)}%)")
    return "\n".join(lines)


def parse_date_range(timeframe: str) -> Tuple[datetime, datetime]:
    """Parse a timeframe string into start/end dates."""
    now = datetime.now()
    mapping = {
        "1d": timedelta(days=1),
        "1w": timedelta(weeks=1),
        "1m": timedelta(days=30),
        "3m": timedelta(days=90),
    }
    delta = mapping.get(timeframe, timedelta(weeks=1))
    return now - delta, now


def format_news_item(item: Dict) -> str:
    """Format a news analysis item for display."""
    sentiment = item.get("sentiment", "NEUTRAL")
    score = item.get("score", 0)
    emoji = "🟢" if score > 0 else "🔴" if score < 0 else "⚪"
    return f"{emoji} [{item.get('source', 'Unknown')}] {item.get('title', 'No title')} — Sentiment: {sentiment} ({score})"
