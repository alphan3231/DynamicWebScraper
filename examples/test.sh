#!/bin/bash

# Simple test script for the Dynamic Web Scraper API

echo "🧪 Testing Dynamic Web Scraper API"
echo "=================================="
echo ""

# Check if server is running
echo "1. Health Check..."
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

# Test basic scraping
echo "2. Testing basic scrape (books.toscrape.com)..."
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    "strategy": "hybrid"
  }' | python3 -m json.tool

echo ""
echo "✅ Tests completed!"
