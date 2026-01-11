import google.generativeai as genai
from typing import Dict, Any, Optional, List
import base64
from io import BytesIO
from PIL import Image

from config import get_settings
from utils import logger
from models import FieldDefinition


class AIAnalyzer:
    """AI-powered content analyzer using Gemini Vision"""
    
    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
    async def analyze_screenshot(
        self,
        screenshot_bytes: bytes,
        url: str,
        custom_fields: Optional[List[FieldDefinition]] = None
    ) -> Dict[str, Any]:
        """
        Analyze screenshot using Gemini Vision to extract structured data
        
        Args:
            screenshot_bytes: Screenshot image as bytes
            url: URL of the page
            custom_fields: Optional custom fields to extract
            
        Returns:
            Dict with extracted fields and confidence scores
        """
        
        try:
            logger.info(f"Starting Vision AI analysis for {url}")
            
            # Convert bytes to PIL Image
            image = Image.open(BytesIO(screenshot_bytes))
            
            # Build prompt
            prompt = self._build_vision_prompt(custom_fields)
            
            # Send to Gemini Vision
            response = self.model.generate_content([prompt, image])
            
            # Parse response
            extracted_data = self._parse_vision_response(response.text)
            
            logger.info(f"Vision AI extracted {len(extracted_data)} fields")
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"Vision AI analysis failed: {str(e)}")
            return {}
    
    def _build_vision_prompt(self, custom_fields: Optional[List[FieldDefinition]] = None) -> str:
        """Build prompt for Gemini Vision"""
        
        base_prompt = """You are an expert web scraper analyzing a screenshot of a web page.
Extract the following information from the image and return it in a structured JSON format.

**Default fields to extract:**
- title: The main title or heading of the page/product
- price: Any price information (with currency symbol)
- stock: Stock availability status (In Stock, Out of Stock, Limited, etc.)
- description: Brief description or summary text
- brand: Brand name if visible
- rating: Rating score if visible (e.g. 4.5/5)
- category: Product category or page type

"""
        
        if custom_fields:
            base_prompt += "\n**Additional custom fields to extract:**\n"
            for field in custom_fields:
                base_prompt += f"- {field.name}: {field.description}\n"
        
        base_prompt += """
**Important instructions:**
1. Return ONLY valid JSON format, no markdown code blocks
2. For each field, include the value and a confidence score (0.0 to 1.0)
3. If a field is not found, set value to null and confidence to 0.0
4. Be precise and extract exact text as shown in the image
5. For prices, include the full text with currency symbol

**Response format:**
{
  "title": {"value": "...", "confidence": 0.95},
  "price": {"value": "...", "confidence": 0.90},
  "stock": {"value": "...", "confidence": 0.85},
  ...
}
"""
        
        return base_prompt
    
    def _parse_vision_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini Vision response into structured data"""
        
        import json
        import re
        
        try:
            # Remove markdown code blocks if present
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            # Parse JSON
            data = json.loads(cleaned)
            
            # Transform to our format
            result = {}
            for field_name, field_data in data.items():
                if isinstance(field_data, dict) and "value" in field_data:
                    result[field_name] = {
                        "value": field_data["value"],
                        "confidence": field_data.get("confidence", 0.5),
                        "source": "vision"
                    }
                else:
                    # Fallback for simpler format
                    result[field_name] = {
                        "value": field_data,
                        "confidence": 0.7,
                        "source": "vision"
                    }
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Vision AI response as JSON: {e}")
            logger.debug(f"Response text: {response_text}")
            return {}
        except Exception as e:
            logger.error(f"Error parsing Vision AI response: {e}")
            return {}
    
    async def analyze_html_with_ai(
        self,
        html: str,
        url: str,
        custom_fields: Optional[List[FieldDefinition]] = None
    ) -> Dict[str, Any]:
        """
        Analyze HTML content using AI to identify semantic patterns
        This is a fallback/complement to screenshot analysis
        
        Args:
            html: HTML content
            url: URL of the page
            custom_fields: Optional custom fields to extract
            
        Returns:
            Dict with extracted fields and confidence scores
        """
        
        try:
            logger.info(f"Starting HTML AI analysis for {url}")
            
            # Truncate HTML if too long (Gemini has token limits)
            max_length = 30000
            truncated_html = html[:max_length] if len(html) > max_length else html
            
            prompt = self._build_html_prompt(truncated_html, custom_fields)
            
            # Send to Gemini
            response = self.model.generate_content(prompt)
            
            # Parse response
            extracted_data = self._parse_vision_response(response.text)
            
            # Update source to 'html'
            for field in extracted_data.values():
                field["source"] = "html_ai"
            
            logger.info(f"HTML AI extracted {len(extracted_data)} fields")
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"HTML AI analysis failed: {str(e)}")
            return {}
    
    def _build_html_prompt(self, html: str, custom_fields: Optional[List[FieldDefinition]] = None) -> str:
        """Build prompt for HTML analysis"""
        
        prompt = f"""You are an expert web scraper analyzing HTML content.
Extract the following information from the HTML and return it in a structured JSON format.

**HTML Content:**
```html
{html}
```

**Default fields to extract:**
- title: The main title or heading of the page/product
- price: Any price information (with currency symbol)
- stock: Stock availability status
- description: Brief description or summary text
- brand: Brand name if present
- rating: Rating score if present

"""
        
        if custom_fields:
            prompt += "\n**Additional custom fields to extract:**\n"
            for field in custom_fields:
                prompt += f"- {field.name}: {field.description}\n"
        
        prompt += """
**Important instructions:**
1. Return ONLY valid JSON format, no markdown code blocks
2. For each field, include the value and a confidence score (0.0 to 1.0)
3. If a field is not found, set value to null and confidence to 0.0
4. Extract exact text as it appears in HTML

**Response format:**
{
  "title": {"value": "...", "confidence": 0.95},
  "price": {"value": "...", "confidence": 0.90},
  ...
}
"""
        
        return prompt
    
    def merge_results(
        self,
        vision_data: Dict[str, Any],
        html_data: Dict[str, Any],
        parser_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Merge results from multiple sources intelligently
        Prioritize based on confidence scores and source reliability
        
        Args:
            vision_data: Data from Vision AI
            html_data: Data from HTML AI analysis
            parser_data: Data from HTML parser (heuristics)
            
        Returns:
            Merged data with best values from each source
        """
        
        merged = {}
        all_fields = set(vision_data.keys()) | set(html_data.keys()) | set(parser_data.keys())
        
        for field in all_fields:
            candidates = []
            
            # Collect all candidates for this field
            if field in vision_data and vision_data[field].get("value"):
                candidates.append(vision_data[field])
            
            if field in html_data and html_data[field].get("value"):
                candidates.append(html_data[field])
            
            if field in parser_data and parser_data[field]:
                # Parser data doesn't have confidence, assign based on source
                candidates.append({
                    "value": parser_data[field],
                    "confidence": 0.7,  # Default confidence for parser
                    "source": "html_parser"
                })
            
            if not candidates:
                continue
            
            # Select best candidate based on confidence
            best = max(candidates, key=lambda x: x.get("confidence", 0.0))
            
            # If multiple sources agree, increase confidence
            if len(candidates) > 1:
                values = [c.get("value") for c in candidates]
                if len(set(str(v).lower() for v in values)) == 1:  # All values match
                    best["confidence"] = min(0.98, best["confidence"] + 0.1)
                    best["source"] = "hybrid"
            
            merged[field] = best
        
        return merged
