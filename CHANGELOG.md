# Changelog

All notable changes to the Dynamic Web Scraper project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-11

### Added
- 🎉 Initial release of Dynamic Web Scraper
- AI-powered web scraping using Google Gemini Vision API
- Multi-strategy extraction (Vision, HTML, Hybrid)
- Intelligent HTML parser with heuristics for common e-commerce patterns
- Redis caching layer with configurable TTL
- Playwright integration for JavaScript-heavy sites
- FastAPI-based REST API with OpenAPI documentation
- Docker and docker-compose configuration
- Automatic retry with exponential backoff
- Custom field extraction support
- Confidence scoring for extracted fields
- Health check endpoint
- Comprehensive README and examples
- Test scripts (Python and Bash)

### Features
- **Vision Strategy**: Screenshot-based extraction using Gemini Vision
- **HTML Strategy**: Fast heuristic-based HTML parsing
- **Hybrid Strategy**: Intelligent merging of both approaches
- **Caching**: Redis-backed result caching
- **Resilience**: Automatic retries on failure
- **Extensibility**: Support for custom fields

### Supported Fields
- Title
- Price
- Stock status
- Description
- Images
- Rating
- Brand
- Category
- Custom fields via API

## [Unreleased]

### Planned Features
- Rate limiting
- API key authentication
- Prometheus metrics
- Webhook notifications for completed scrapes
- Batch scraping endpoint
- Scheduled scraping (cron-like)
- Support for additional AI models
- PDF export of scraped data
- GraphQL API
- Web UI dashboard
