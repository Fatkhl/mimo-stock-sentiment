"""
Demo script for MiMo Stock Sentiment Analyzer.
"""

import asyncio
import json
from src.core.engine import StockSentimentEngine
from src.utils.helpers import format_portfolio_summary, extract_tickers


async def main():
    print("=" * 60)
    print("📈 MiMo Stock Sentiment Analyzer — Demo")
    print("=" * 60)

    engine = StockSentimentEngine(api_key="demo-key")

    # Demo case 1: Analyze popular tech stocks
    print("\n🔍 Analyzing: AAPL, TSLA, NVDA")
    print("-" * 40)
    result = await engine.process({"tickers": ["AAPL", "TSLA", "NVDA"], "timeframe": "1w"})
    print(format_portfolio_summary(result.get("stock_scores", {})))
    print(f"\nMarket Outlook: {result.get('market_outlook', 'N/A')}")

    # Demo case 2: Extract tickers from text
    print("\n📝 Ticker Extraction Demo")
    print("-" * 40)
    text = "Should I buy AAPL or hold TSLA? What about MSFT?"
    tickers = extract_tickers(text)
    print(f"Text: '{text}'")
    print(f"Extracted: {tickers}")

    print("\n✅ Demo complete!")


if __name__ == "__main__":
    asyncio.run(main())
