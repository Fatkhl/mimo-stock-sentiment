# 📈 MiMo Stock Sentiment Analyzer

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![MiMo](https://img.shields.io/badge/AI-MiMo%20V2.5-orange)
![Flask](https://img.shields.io/badge/Web-Flask%203.0-red)

> 📊 AI-powered Stock Sentiment Analyzer — scrape financial news, analyze sentiment per stock, and get buy/sell/hold recommendations with confidence scores.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│           Web Dashboard (HTML/JS)           │
├─────────────────────────────────────────────┤
│              Flask API Server               │
├──────────┬──────────┬───────────────────────┤
│  News    │Sentiment │  Stock Scoring        │
│ Scraper  │ Analyzer │  Engine               │
├──────────┴──────────┴───────────────────────┤
│        StockSentimentEngine (MiMo V2.5)     │
├─────────────────────────────────────────────┤
│       Financial News DB & Cache             │
└─────────────────────────────────────────────┘
```

## 🚀 Quick Start

```bash
git clone https://github.com/Fatkhl/mimo-stock-sentiment.git
cd mimo-stock-sentiment
pip install -r requirements.txt
export MIMO_API_KEY="your-api-key"
python -m src.app
```

## 📖 Usage

### Python API
```python
from src.core.engine import StockSentimentEngine

engine = StockSentimentEngine()
result = await engine.process({
    "tickers": ["AAPL", "TSLA"],
    "timeframe": "1w"
})
```

### curl
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"tickers": ["AAPL", "TSLA"], "timeframe": "1w"}'
```

## ⚙️ Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | MiMo API Key | — |
| `PORT` | Server port | 5000 |
| `MIMO_MODEL` | Model name | MiMo-V2.5 |

## 📊 Performance

- ⏱️ Average response: ~3s per ticker
- 🎯 Sentiment accuracy: Based on financial NLP benchmarks
- 💾 Memory usage: ~200MB

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit and push
4. Open a Pull Request

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

> ⚠️ **Disclaimer**: This is for educational purposes only. Not financial advice.
