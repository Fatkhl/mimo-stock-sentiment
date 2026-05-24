"""
Tests for the StockSentimentEngine.
"""

import pytest
import asyncio
from unittest.mock import patch, MagicMock
from src.core.engine import StockSentimentEngine, SentimentResult
from src.utils.helpers import (
    extract_tickers, sentiment_to_numeric, compute_aggregate_score,
    recommendation_from_score, risk_level_from_score
)


class TestStockSentimentEngine:
    """Test suite for StockSentimentEngine."""

    def setup_method(self):
        self.engine = StockSentimentEngine(api_key="test-key")

    def test_fetch_news(self):
        """Test that news items are generated for tickers."""
        news = self.engine._fetch_recent_news(["AAPL", "TSLA"])
        assert len(news) > 0
        assert any("AAPL" in item.title for item in news)

    def test_build_prompt(self):
        """Test prompt construction."""
        news = self.engine._fetch_recent_news(["AAPL"])
        prompt = self.engine._build_user_prompt(["AAPL"], "1w", news)
        assert "AAPL" in prompt
        assert "Apple" in prompt

    def test_parse_response(self):
        """Test JSON response parsing."""
        raw = '{"news_analysis": [{"title": "Test", "sentiment": "BULLISH", "score": 1}], "stock_scores": {"AAPL": {"sentiment_score": 45, "confidence": 80, "recommendation": "BUY"}}, "market_outlook": "Bullish", "portfolio_risk": "medium"}'
        result = self.engine._parse_response(raw)
        assert len(result.news_analysis) == 1
        assert "AAPL" in result.stock_scores
        assert result.market_outlook == "Bullish"

    def test_fallback_response(self):
        """Test fallback generation."""
        raw = self.engine._generate_fallback(["AAPL"])
        assert "AAPL" in raw
        assert "HOLD" in raw


class TestHelpers:
    """Test utility functions."""

    def test_extract_tickers(self):
        assert extract_tickers("I like AAPL and TSLA") == ["AAPL", "TSLA"]

    def test_sentiment_to_numeric(self):
        assert sentiment_to_numeric("BULLISH") == 1
        assert sentiment_to_numeric("BEARISH") == -1
        assert sentiment_to_numeric("NEUTRAL") == 0

    def test_aggregate_score(self):
        score = compute_aggregate_score([1, 1, 0, 2])
        assert score > 0

    def test_recommendation_from_score(self):
        assert recommendation_from_score(30) == "BUY"
        assert recommendation_from_score(-30) == "SELL"
        assert recommendation_from_score(5) == "HOLD"
