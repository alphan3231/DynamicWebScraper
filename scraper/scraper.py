from playwright.async_api import async_playwright, Browser, Page
from typing import Dict, Any, Optional, List
import asyncio
from io import BytesIO

from config import get_settings
from utils import logger
from models import ExtractionStrategy, FieldDefinition, ExtractedField
from scraper.html_parser import HTMLParser
from scraper.ai_analyzer import AIAnalyzer


class WebScraper:
    """Main web scraper orchestrator using Playwright and AI"""
    
    def __init__(self):
        self.settings = get_settings()
        self.ai_analyzer = AIAnalyzer()
        self._browser: Optional[Browser] = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def initialize(self):
        """Initialize Playwright browser"""
        if not self._browser:
            playwright = await async_playwright().start()
            self._browser = await playwright.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            logger.info("Playwright browser initialized")
    
    async def close(self):
        """Close browser"""
        if self._browser:
            await self._browser.close()
            self._browser = None
            logger.info("Playwright browser closed")
    
    async def scrape(
        self,
        url: str,
        strategy: ExtractionStrategy = ExtractionStrategy.HYBRID,
        custom_fields: Optional[List[FieldDefinition]] = None
    ) -> Dict[str, ExtractedField]:
        """
        Scrape a web page and extract structured data
        
        Args:
            url: URL to scrape
            strategy: Extraction strategy (vision, html, or hybrid)
            custom_fields: Optional custom fields to extract
            
        Returns:
            Dictionary of extracted fields
        """
        
        logger.info(f"Scraping {url} with strategy: {strategy}")
        
        # Initialize browser if not already done
        if not self._browser:
            await self.initialize()
        
        # Create new page
        page = await self._browser.new_page()
        
        try:
            # Set user agent
            await page.set_extra_http_headers({
                'User-Agent': self.settings.user_agent
            })
            
            # Navigate to page
            logger.info(f"Loading page: {url}")
            await page.goto(
                url,
                wait_until="networkidle",
                timeout=self.settings.scraping_timeout
            )
            
            # Wait a bit for dynamic content
            await asyncio.sleep(2)
            
            # Get HTML content
            html_content = await page.content()
            
            # Initialize result containers
            vision_data = {}
            html_ai_data = {}
            parser_data = {}
            
            # Strategy: VISION or HYBRID
            if strategy in [ExtractionStrategy.VISION, ExtractionStrategy.HYBRID]:
                # Take screenshot
                screenshot_bytes = await page.screenshot(full_page=False)
                logger.info(f"Screenshot captured ({len(screenshot_bytes)} bytes)")
                
                # Analyze with Vision AI
                vision_data = await self.ai_analyzer.analyze_screenshot(
                    screenshot_bytes,
                    url,
                    custom_fields
                )
            
            # Strategy: HTML or HYBRID
            if strategy in [ExtractionStrategy.HTML, ExtractionStrategy.HYBRID]:
                # Parse HTML with heuristics
                parser = HTMLParser(html_content, url)
                parser_data = parser.extract_all()
                logger.info(f"HTML parser extracted {len(parser_data)} fields")
                
                # Optionally use AI for HTML analysis (commented out to save API calls)
                # html_ai_data = await self.ai_analyzer.analyze_html_with_ai(
                #     html_content,
                #     url,
                #     custom_fields
                # )
            
            # Merge results based on strategy
            if strategy == ExtractionStrategy.HYBRID:
                merged_data = self.ai_analyzer.merge_results(
                    vision_data,
                    html_ai_data,
                    parser_data
                )
            elif strategy == ExtractionStrategy.VISION:
                merged_data = vision_data
            else:  # HTML
                # Convert parser data to expected format
                merged_data = {}
                for key, value in parser_data.items():
                    if value:
                        merged_data[key] = {
                            "value": value,
                            "confidence": 0.7,
                            "source": "html_parser"
                        }
            
            # Convert to ExtractedField format
            extracted_fields = {}
            for field_name, field_data in merged_data.items():
                if isinstance(field_data, dict) and "value" in field_data:
                    extracted_fields[field_name] = ExtractedField(
                        name=field_name,
                        value=field_data["value"],
                        confidence=field_data.get("confidence", 0.5),
                        source=field_data.get("source", "unknown")
                    )
            
            logger.info(f"Scraping completed. Extracted {len(extracted_fields)} fields")
            
            return extracted_fields
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            raise
        
        finally:
            await page.close()
    
    async def scrape_with_retry(
        self,
        url: str,
        strategy: ExtractionStrategy = ExtractionStrategy.HYBRID,
        custom_fields: Optional[List[FieldDefinition]] = None,
        max_retries: Optional[int] = None
    ) -> Dict[str, ExtractedField]:
        """
        Scrape with automatic retry on failure
        
        Args:
            url: URL to scrape
            strategy: Extraction strategy
            custom_fields: Optional custom fields
            max_retries: Maximum retry attempts (default from settings)
            
        Returns:
            Dictionary of extracted fields
        """
        
        if max_retries is None:
            max_retries = self.settings.max_retries
        
        last_error = None
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Scrape attempt {attempt + 1}/{max_retries} for {url}")
                return await self.scrape(url, strategy, custom_fields)
            
            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                
                if attempt < max_retries - 1:
                    # Wait before retry (exponential backoff)
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    await asyncio.sleep(wait_time)
        
        # All retries failed
        logger.error(f"All {max_retries} attempts failed for {url}")
        raise last_error
