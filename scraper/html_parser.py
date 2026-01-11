from bs4 import BeautifulSoup
from typing import Dict, Optional, Any, List
import re
import json
from utils import logger


class HTMLParser:
    """Intelligent HTML parser with heuristics for common e-commerce patterns"""
    
    def __init__(self, html: str, url: str):
        self.html = html
        self.url = url
        self.soup = BeautifulSoup(html, 'lxml')
        
    def extract_all(self) -> Dict[str, Any]:
        """Extract all common fields from HTML"""
        
        return {
            "title": self.extract_title(),
            "price": self.extract_price(),
            "stock": self.extract_stock(),
            "description": self.extract_description(),
            "images": self.extract_images(),
            "rating": self.extract_rating(),
            "brand": self.extract_brand(),
            "structured_data": self.extract_structured_data()
        }
    
    def extract_title(self) -> Optional[str]:
        """Extract page/product title using multiple strategies"""
        
        # Strategy 1: og:title meta tag
        og_title = self.soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"]
        
        # Strategy 2: twitter:title meta tag
        twitter_title = self.soup.find("meta", attrs={"name": "twitter:title"})
        if twitter_title and twitter_title.get("content"):
            return twitter_title["content"]
        
        # Strategy 3: h1 tag
        h1 = self.soup.find("h1")
        if h1:
            return h1.get_text(strip=True)
        
        # Strategy 4: title tag
        title_tag = self.soup.find("title")
        if title_tag:
            return title_tag.get_text(strip=True)
        
        return None
    
    def extract_price(self) -> Optional[str]:
        """Extract price using common patterns"""
        
        # Common price-related keywords
        price_keywords = [
            "price", "fiyat", "ücret", "tutar", "cost", "amount",
            "current-price", "product-price", "sale-price"
        ]
        
        # Strategy 1: Look for common price classes/ids
        for keyword in price_keywords:
            # Check class names
            elements = self.soup.find_all(class_=re.compile(keyword, re.IGNORECASE))
            for elem in elements:
                price = self._extract_price_from_text(elem.get_text())
                if price:
                    return price
            
            # Check id attributes
            elem = self.soup.find(id=re.compile(keyword, re.IGNORECASE))
            if elem:
                price = self._extract_price_from_text(elem.get_text())
                if price:
                    return price
        
        # Strategy 2: Schema.org structured data
        structured_price = self.extract_structured_data().get("price")
        if structured_price:
            return structured_price
        
        # Strategy 3: Find currency symbols in text
        currency_pattern = re.compile(r'[₺$€£¥]\s*[\d,\.]+|[\d,\.]+\s*[₺$€£¥TL]')
        for text in self.soup.stripped_strings:
            match = currency_pattern.search(text)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_price_from_text(self, text: str) -> Optional[str]:
        """Extract price value from text"""
        # Match patterns like: $99.99, 99.99$, ₺1,299.99, 1.299,99 TL
        patterns = [
            r'[₺$€£¥]\s*[\d,\.]+',
            r'[\d,\.]+\s*[₺$€£¥TL]',
            r'[\d,\.]+\s*TL'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        return None
    
    def extract_stock(self) -> Optional[str]:
        """Extract stock availability status"""
        
        stock_keywords = {
            "in_stock": ["in stock", "stokta", "available", "mevcut", "disponible"],
            "out_of_stock": ["out of stock", "stok yok", "tükendi", "unavailable", "sold out"],
            "limited": ["limited", "sınırlı", "son", "few left", "az kaldı"]
        }
        
        page_text = self.soup.get_text().lower()
        
        # Check for each stock status
        for status, keywords in stock_keywords.items():
            for keyword in keywords:
                if keyword in page_text:
                    if status == "in_stock":
                        return "In Stock"
                    elif status == "out_of_stock":
                        return "Out of Stock"
                    elif status == "limited":
                        return "Limited Stock"
        
        # Check structured data
        structured = self.extract_structured_data()
        if "availability" in structured:
            return structured["availability"]
        
        return None
    
    def extract_description(self) -> Optional[str]:
        """Extract product/page description"""
        
        # Strategy 1: meta description
        meta_desc = self.soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            return meta_desc["content"]
        
        # Strategy 2: og:description
        og_desc = self.soup.find("meta", property="og:description")
        if og_desc and og_desc.get("content"):
            return og_desc["content"]
        
        # Strategy 3: Look for description class/id
        desc_elem = self.soup.find(class_=re.compile("description", re.IGNORECASE))
        if desc_elem:
            return desc_elem.get_text(strip=True)[:500]  # Limit to 500 chars
        
        return None
    
    def extract_images(self) -> List[str]:
        """Extract product/page images"""
        
        images = []
        
        # Strategy 1: og:image
        og_image = self.soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            images.append(og_image["content"])
        
        # Strategy 2: Images with product-related classes
        product_keywords = ["product", "main", "primary", "hero", "gallery"]
        for keyword in product_keywords:
            img_tags = self.soup.find_all("img", class_=re.compile(keyword, re.IGNORECASE))
            for img in img_tags[:3]:  # Limit to 3 images
                src = img.get("src") or img.get("data-src")
                if src and src not in images:
                    images.append(src)
        
        return images[:5]  # Maximum 5 images
    
    def extract_rating(self) -> Optional[str]:
        """Extract rating/review score"""
        
        # Look for common rating patterns
        rating_keywords = ["rating", "review", "star", "puan", "değerlendirme"]
        
        for keyword in rating_keywords:
            elements = self.soup.find_all(class_=re.compile(keyword, re.IGNORECASE))
            for elem in elements:
                text = elem.get_text()
                # Match patterns like: 4.5, 4.5/5, 4.5 out of 5
                match = re.search(r'(\d+\.?\d*)\s*(?:/\s*5|out of 5)?', text)
                if match:
                    return match.group(1)
        
        # Check structured data
        structured = self.extract_structured_data()
        if "rating" in structured:
            return structured["rating"]
        
        return None
    
    def extract_brand(self) -> Optional[str]:
        """Extract brand name"""
        
        # Strategy 1: meta tag
        brand_meta = self.soup.find("meta", property="og:brand")
        if brand_meta and brand_meta.get("content"):
            return brand_meta["content"]
        
        # Strategy 2: Look for brand class/id
        brand_elem = self.soup.find(class_=re.compile("brand", re.IGNORECASE))
        if brand_elem:
            return brand_elem.get_text(strip=True)
        
        # Strategy 3: Structured data
        structured = self.extract_structured_data()
        if "brand" in structured:
            return structured["brand"]
        
        return None
    
    def extract_structured_data(self) -> Dict[str, Any]:
        """Extract JSON-LD and Schema.org structured data"""
        
        result = {}
        
        # Find JSON-LD scripts
        json_ld_scripts = self.soup.find_all("script", type="application/ld+json")
        
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                
                # Handle array of schemas
                if isinstance(data, list):
                    for item in data:
                        self._parse_schema_org(item, result)
                else:
                    self._parse_schema_org(data, result)
                    
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON-LD structured data")
                continue
        
        return result
    
    def _parse_schema_org(self, data: Dict, result: Dict):
        """Parse Schema.org data and extract relevant fields"""
        
        if not isinstance(data, dict):
            return
        
        schema_type = data.get("@type", "")
        
        if "Product" in schema_type:
            if "name" in data:
                result["title"] = data["name"]
            if "brand" in data:
                brand = data["brand"]
                if isinstance(brand, dict):
                    result["brand"] = brand.get("name", "")
                else:
                    result["brand"] = brand
            
            # Offers data
            if "offers" in data:
                offers = data["offers"]
                if isinstance(offers, dict):
                    if "price" in offers:
                        result["price"] = str(offers["price"])
                    if "availability" in offers:
                        avail = offers["availability"]
                        if "InStock" in avail:
                            result["availability"] = "In Stock"
                        elif "OutOfStock" in avail:
                            result["availability"] = "Out of Stock"
            
            # Rating
            if "aggregateRating" in data:
                rating_data = data["aggregateRating"]
                if "ratingValue" in rating_data:
                    result["rating"] = str(rating_data["ratingValue"])
        
        return result
