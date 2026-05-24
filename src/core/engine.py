"""
StockSentimentEngine — AI Stock Sentiment Analyzer powered by MiMo V2.5

Scrapes financial news, analyzes sentiment per stock ticker,
and generates buy/sell/hold recommendations with confidence scores.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta

import requests

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert financial analyst AI specializing in stock market sentiment analysis.

Given a set of news headlines and articles about specific stocks, you must:

1. NEWS ANALYSIS: For each article, identify which stocks are mentioned and extract key information.
2. SENTIMENT SCORING: Rate each piece of news sentiment on a scale:
   - VERY_BEARISH (-2), BEARISH (-1), NEUTRAL (0), BULLISH (1), VERY_BULLISH (+2)
3. STOCK SCORING: For each ticker, aggregate sentiments and provide:
   - Overall sentiment score (-100 to +100)
   - Confidence level (0-100%)
   - Key drivers (bullish and bearish factors)
4. RECOMMENDATION: Based on sentiment analysis, recommend:
   - BUY, SELL, or HOLD
   - Position sizing suggestion (small/medium/large)
   - Risk level (low/medium/high)
5. MARKET OUTLOOK: Brief market context

Respond in structured JSON:
{
  "news_analysis": [{"title": "...", "sentiment": "...", "score": N, "key_points": [...]}],
  "stock_scores": {
    "TICKER": {
      "sentiment_score": N,
      "confidence": N,
      "recommendation": "BUY/SELL/HOLD",
      "position_suggestion": "small/medium/large",
      "risk_level": "low/medium/high",
      "bullish_factors": [...],
      "bearish_factors": [...],
      "summary": "..."
    }
  },
  "market_outlook": "...",
  "portfolio_risk": "low/medium/high",
  "disclaimer": "This is for educational purposes only."
}
"""

# Simulated financial news sources
NEWS_RSS_FEEDS = [
    "https://feeds.finance.yahoo.com/rss/2.0/headline",
    "https://www.marketwatch.com/rss/topstories",
    "https://feeds.bloomberg.com/markets/news.rss",
]

# Well-known ticker descriptions for context
TICKER_INFO = {
    "AAPL": "Apple Inc. - Technology, consumer electronics",
    "TSLA": "Tesla Inc. - Electric vehicles, clean energy",
    "GOOGL": "Alphabet Inc. - Search, advertising, cloud",
    "AMZN": "Amazon.com Inc. - E-commerce, cloud computing",
    "MSFT": "Microsoft Corp. - Software, cloud services",
    "NVDA": "NVIDIA Corp. - Semiconductors, AI chips",
    "META": "Meta Platforms Inc. - Social media, VR/AR",
    "JPM": "JPMorgan Chase - Banking, financial services",
    "V": "Visa Inc. - Payment processing",
    "JNJ": "Johnson & Johnson - Healthcare, pharmaceuticals",
}


@dataclass
class NewsItem:
    """A single news article."""
    title: str
    source: str = ""
    url: str = ""
    published: str = ""
    summary: str = ""
    tickers: List[str] = field(default_factory=list)


@dataclass
class StockScore:
    """Aggregated score for a single stock ticker."""
    ticker: str
    sentiment_score: float = 0.0
    confidence: float = 0.0
    recommendation: str = "HOLD"
    position_suggestion: str = "small"
    risk_level: str = "medium"
    bullish_factors: List[str] = field(default_factory=list)
    bearish_factors: List[str] = field(default_factory=list)
    summary: str = ""


@dataclass
class SentimentResult:
    """Complete sentiment analysis result."""
    news_analysis: List[Dict] = field(default_factory=list)
    stock_scores: Dict[str, Dict] = field(default_factory=dict)
    market_outlook: str = ""
    portfolio_risk: str = "medium"
    disclaimer: str = "For educational purposes only. Not financial advice."
    raw_response: str = ""
    timestamp: str = ""


class StockSentimentEngine:
    """AI-powered stock sentiment analysis engine using MiMo V2.5."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("MIMO_API_KEY", "")
        self.api_url = os.environ.get(
            "MIMO_API_URL",
            "https://api.xiaomi.com/v1/chat/completions"
        )
        self.model = os.environ.get("MIMO_MODEL", "MiMo-V2.5")
        self.ticker_info = TICKER_INFO
        self.news_cache: List[NewsItem] = []

    def _fetch_recent_news(self, tickers: List[str], timeframe: str = "1w") -> List[NewsItem]:
        """
        Fetch recent news headlines for given tickers.
        In production this would scrape RSS feeds; here we generate
        representative headlines for demonstration.
        """
        news_items = []
        for ticker in tickers:
            info = self.ticker_info.get(ticker, f"{ticker} - Stock")
            # Generate representative headlines for demo
            demo_headlines = [
                f"{ticker} reports strong quarterly earnings, beats analyst expectations",
                f"Market analysts upgrade {ticker} to 'Outperform' rating",
                f"{ticker} faces regulatory scrutiny in European markets",
                f"Institutional investors increase positions in {ticker}",
                f"{ticker} announces new product launch, shares rally",
            ]
            for i, title in enumerate(demo_headlines):
                news_items.append(NewsItem(
                    title=title,
                    source="Financial News Wire",
                    url=f"https://finance.example.com/{ticker.lower()}/article/{i}",
                    published=(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"),
                    summary=f"Recent developments regarding {ticker}",
                    tickers=[ticker]
                ))
        self.news_cache = news_items
        return news_items

    def _build_user_prompt(self, tickers: List[str], timeframe: str,
                           news: List[NewsItem]) -> str:
        """Build the analysis prompt."""
        prompt = f"Analyze the following financial news for stock tickers: {', '.join(tickers)}\n"
        prompt += f"Timeframe: {timeframe}\n\n"
        prompt += "Recent News Headlines:\n"
        for item in news:
            prompt += f"  - [{item.source}] {item.title} (Published: {item.published})\n"
        prompt += "\nTicker Context:\n"
        for ticker in tickers:
            info = self.ticker_info.get(ticker, f"{ticker} - Stock")
            prompt += f"  - {ticker}: {info}\n"
        prompt += "\nPlease provide your sentiment analysis with confidence scores and recommendations."
        return prompt

    def _parse_response(self, raw: str) -> SentimentResult:
        """Parse the MiMo response into structured SentimentResult."""
        result = SentimentResult(raw_response=raw, timestamp=datetime.now().isoformat())
        try:
            json_start = raw.find('{')
            json_end = raw.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                data = json.loads(raw[json_start:json_end])
                result.news_analysis = data.get("news_analysis", [])
                result.stock_scores = data.get("stock_scores", {})
                result.market_outlook = data.get("market_outlook", "")
                result.portfolio_risk = data.get("portfolio_risk", "medium")
                result.disclaimer = data.get("disclaimer", result.disclaimer)
        except (json.JSONDecodeError, AttributeError):
            result.market_outlook = "Unable to parse structured response"
        return result

    def _generate_fallback(self, tickers: List[str]) -> str:
        """Generate fallback response when API is unavailable."""
        stock_scores = {}
        for ticker in tickers:
            stock_scores[ticker] = {
                "sentiment_score": 0,
                "confidence": 50,
                "recommendation": "HOLD",
                "position_suggestion": "small",
                "risk_level": "medium",
                "bullish_factors": ["Insufficient data for analysis"],
                "bearish_factors": ["API unavailable"],
                "summary": "Unable to perform real-time analysis. Please try again later."
            }
        return json.dumps({
            "news_analysis": [],
            "stock_scores": stock_scores,
            "market_outlook": "Analysis unavailable — MiMo API not reachable.",
            "portfolio_risk": "unknown",
            "disclaimer": "Fallback response. Not financial advice."
        })

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process stock ticker data through MiMo V2.5.

        Args:
            input_data: Dictionary with keys: tickers, timeframe

        Returns:
            Dictionary with sentiment analysis results
        """
        tickers = [t.upper().strip() for t in input_data.get("tickers", [])]
        timeframe = input_data.get("timeframe", "1w")

        if not tickers:
            return {"error": "No tickers provided"}

        # Fetch news
        news = self._fetch_recent_news(tickers, timeframe)

        # Build prompt
        user_prompt = self._build_user_prompt(tickers, timeframe, news)

        # Call MiMo API
        try:
            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 2000,
                },
                timeout=30,
            )
            response.raise_for_status()
            raw_content = response.json()["choices"][0]["message"]["content"]
        except requests.RequestException as e:
            logger.error("MiMo API call failed: %s", e)
            raw_content = self._generate_fallback(tickers)

        result = self._parse_response(raw_content)
        return asdict(result)
