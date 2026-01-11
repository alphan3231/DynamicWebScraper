# 🤖 Dynamic Web Scraper

AI-powered web scraping microservice that dynamically extracts structured data from any website using Vision AI and intelligent HTML parsing. Unlike traditional scrapers that break when designs change, this service adapts automatically.

## ✨ Features

- 🧠 **AI-Powered**: Uses Google Gemini Vision API for intelligent data extraction
- 🔄 **Dynamic Adaptation**: Adapts to design changes automatically
- 🎯 **Multi-Strategy**: Hybrid approach combining Vision AI + HTML parsing
- ⚡ **Performance**: Redis caching with configurable TTL
- 🐳 **Containerized**: Docker & docker-compose ready
- 🔁 **Resilient**: Automatic retry with exponential backoff
- 📊 **Structured Output**: Clean JSON API responses
- 🌐 **JavaScript Support**: Playwright-based rendering

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP POST /analyze
       ▼
┌─────────────────────┐
│   FastAPI Server    │
│  (main.py)          │
└─────────┬───────────┘
          │
    ┌─────▼─────┐
    │  Cache?   │──── Yes ───► Return cached result
    └─────┬─────┘
          │ No
          ▼
┌─────────────────────┐
│   Web Scraper       │
│  (Playwright)       │
└────┬──────────┬─────┘
     │          │
     │          │
     ▼          ▼
┌─────────┐  ┌─────────────┐
│Take     │  │Extract      │
│Screenshot│  │HTML         │
└────┬────┘  └──────┬──────┘
     │              │
     ▼              ▼
┌──────────┐  ┌──────────────┐
│Gemini    │  │HTML Parser   │
│Vision AI │  │(Heuristics)  │
└────┬─────┘  └──────┬───────┘
     │              │
     └──────┬───────┘
            │ Merge Results
            ▼
    ┌───────────────┐
    │ JSON Response │
    └───────┬───────┘
            │
            ▼
       Cache & Return
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Google Gemini API Key ([Get it here](https://makersuite.google.com/app/apikey))

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd DynamicWebScraper

# Copy environment template
cp .env.example .env

# Edit .env and add your Gemini API key
nano .env
```

### 2. Run with Docker

```bash
# Start services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Check health
curl http://localhost:8000/health
```

### 3. Test the API

```bash
# Analyze a product page (example)
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/product",
    "strategy": "hybrid"
  }'
```

### Using Development Script

For easier development workflow:

```bash
# Install dependencies
python scripts/dev.py install

# Run development server
python scripts/dev.py dev

# Run tests
python scripts/dev.py test

# See all commands
python scripts/dev.py help
```

## 📖 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Endpoints

#### `POST /analyze`

Extract structured data from a web page.

**Request Body:**

```json
{
  "url": "https://example.com/product",
  "strategy": "hybrid",
  "custom_fields": [
    {
      "name": "warranty",
      "description": "Product warranty information",
      "required": false
    }
  ],
  "force_refresh": false
}
```

**Parameters:**

- `url` (required): URL to scrape
- `strategy` (optional): `"vision"`, `"html"`, or `"hybrid"` (default: `"hybrid"`)
- `custom_fields` (optional): Additional fields to extract
- `force_refresh` (optional): Skip cache (default: `false`)

**Response:**

```json
{
  "url": "https://example.com/product",
  "title": "Example Product",
  "extracted_data": {
    "price": {
      "name": "price",
      "value": "$99.99",
      "confidence": 0.95,
      "source": "hybrid"
    },
    "stock": {
      "name": "stock",
      "value": "In Stock",
      "confidence": 0.88,
      "source": "vision"
    },
    "title": {
      "name": "title",
      "value": "Example Product",
      "confidence": 0.98,
      "source": "hybrid"
    }
  },
  "metadata": {
    "strategy_used": "hybrid",
    "timestamp": "2026-01-11T12:00:00",
    "total_fields": 3
  },
  "cached": false,
  "extraction_time_ms": 2450
}
```

#### `GET /health`

Health check endpoint.

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "redis_connected": true
}
```

## ⚙️ Configuration

Edit `.env` file:

```bash
# Required
GEMINI_API_KEY=your_api_key_here

# Optional (with defaults)
REDIS_HOST=localhost
REDIS_PORT=6379
CACHE_TTL=3600
ENABLE_CACHE=true
SCRAPING_TIMEOUT=30000
MAX_RETRIES=3
```

## 🧪 Development Setup

### Local Development (without Docker)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Copy .env
cp .env.example .env
# Edit .env with your API key

# Start Redis (required)
docker run -d -p 6379:6379 redis:7-alpine

# Run the server
python main.py
# Or with auto-reload
uvicorn main:app --reload
```

## 🎯 Extraction Strategies

### 1. Vision (`strategy: "vision"`)
- Takes screenshot of the page
- Uses Gemini Vision API to extract data
- Best for: Visual content, complex layouts
- Slower but more accurate for visual elements

### 2. HTML (`strategy: "html"`)
- Parses HTML with heuristics
- Extracts structured data (JSON-LD, Schema.org)
- Best for: Fast extraction, text-heavy pages
- Faster but may miss visual-only content

### 3. Hybrid (`strategy: "hybrid"`) ⭐ **Recommended**
- Combines both approaches
- Merges results intelligently based on confidence
- Best accuracy and coverage
- Slightly slower but most reliable

## 📊 Supported Fields

Default fields extracted:
- `title` - Page/product title
- `price` - Price with currency
- `stock` - Availability status
- `description` - Product description
- `images` - Product images (URLs)
- `rating` - Rating score
- `brand` - Brand name
- `category` - Product category

Plus any custom fields you define!

## 🔒 Production Considerations

1. **Rate Limiting**: Add rate limiting to prevent abuse
2. **Authentication**: Implement API key authentication
3. **Monitoring**: Add Prometheus/Grafana for metrics
4. **Scaling**: Use multiple worker instances behind a load balancer
5. **Error Handling**: Implement dead letter queue for failed scrapes
6. **Compliance**: Respect robots.txt and terms of service

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

MIT License - feel free to use for educational and commercial purposes.

## 🙏 Acknowledgments

- **FastAPI** - Modern web framework
- **Playwright** - Browser automation
- **Google Gemini** - Vision AI
- **Redis** - Caching layer

---

Built with ❤️ for dynamic web scraping
