"""
Flask web application for MiMo Stock Sentiment Analyzer.
"""

import asyncio
import os
from flask import Flask, render_template, request, jsonify
from src.core.engine import StockSentimentEngine
from src.utils.helpers import format_portfolio_summary

app = Flask(__name__, template_folder="src/templates")
engine = StockSentimentEngine()


@app.route("/")
def index():
    """Render the main stock sentiment dashboard."""
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze_stocks():
    """API endpoint for stock sentiment analysis."""
    data = request.get_json()
    if not data or "tickers" not in data:
        return jsonify({"error": "Please provide at least one stock ticker"}), 400

    tickers = data["tickers"]
    if isinstance(tickers, str):
        tickers = [t.strip().upper() for t in tickers.split(",") if t.strip()]

    if not tickers:
        return jsonify({"error": "No valid tickers provided"}), 400

    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(engine.process({
            "tickers": tickers,
            "timeframe": data.get("timeframe", "1w"),
        }))
    finally:
        loop.close()

    # Add portfolio summary
    result["portfolio_summary"] = format_portfolio_summary(result.get("stock_scores", {}))
    return jsonify(result)


@app.route("/api/watchlist", methods=["GET"])
def get_watchlist():
    """Get a default watchlist of popular tickers."""
    from src.core.engine import TICKER_INFO
    return jsonify({"tickers": list(TICKER_INFO.keys()), "info": TICKER_INFO})


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "mimo-stock-sentiment"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
