#!/usr/bin/env python3
"""
Example usage of the Dynamic Web Scraper API
"""

import httpx
import json
import asyncio


async def test_basic_scrape():
    """Test basic scraping with hybrid strategy"""
    
    url = "http://localhost:8000/analyze"
    
    # Example: Scrape a product page
    request_data = {
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        "strategy": "hybrid",
        "force_refresh": False
    }
    
    print("🚀 Sending scrape request...")
    print(f"URL: {request_data['url']}")
    print(f"Strategy: {request_data['strategy']}\n")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ Scraping successful!\n")
            print(f"Title: {result.get('title')}")
            print(f"Cached: {result.get('cached')}")
            print(f"Extraction time: {result.get('extraction_time_ms')}ms")
            print(f"\n📊 Extracted Fields ({result['metadata']['total_fields']}):")
            
            for field_name, field_data in result['extracted_data'].items():
                value = field_data['value']
                confidence = field_data['confidence']
                source = field_data['source']
                print(f"  • {field_name}: {value}")
                print(f"    Confidence: {confidence:.2f} | Source: {source}")
            
            print(f"\n📋 Full Response:")
            print(json.dumps(result, indent=2))
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)


async def test_custom_fields():
    """Test scraping with custom fields"""
    
    url = "http://localhost:8000/analyze"
    
    request_data = {
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        "strategy": "hybrid",
        "custom_fields": [
            {
                "name": "availability",
                "description": "Number of items available in stock",
                "required": False
            },
            {
                "name": "product_type",
                "description": "Type or category of the product",
                "required": False
            }
        ]
    }
    
    print("\n🎯 Testing with custom fields...")
    print(f"Custom fields: {[f['name'] for f in request_data['custom_fields']]}\n")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Custom field extraction successful!")
            
            # Check if custom fields were extracted
            for custom_field in request_data['custom_fields']:
                field_name = custom_field['name']
                if field_name in result['extracted_data']:
                    field_data = result['extracted_data'][field_name]
                    print(f"  ✓ {field_name}: {field_data['value']}")
                else:
                    print(f"  ⚠ {field_name}: Not found")
        else:
            print(f"❌ Error: {response.status_code}")


async def test_health_check():
    """Test health check endpoint"""
    
    print("\n🏥 Checking API health...")
    
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/health")
        
        if response.status_code == 200:
            health = response.json()
            print(f"✅ Status: {health['status']}")
            print(f"   Version: {health['version']}")
            print(f"   Redis: {'✓ Connected' if health['redis_connected'] else '✗ Not connected'}")
        else:
            print(f"❌ Health check failed: {response.status_code}")


async def main():
    """Run all tests"""
    
    print("=" * 60)
    print("  Dynamic Web Scraper - API Test Suite")
    print("=" * 60 + "\n")
    
    # Health check
    await test_health_check()
    
    print("\n" + "-" * 60 + "\n")
    
    # Basic scrape
    await test_basic_scrape()
    
    print("\n" + "-" * 60 + "\n")
    
    # Custom fields
    await test_custom_fields()
    
    print("\n" + "=" * 60)
    print("  Tests completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
