from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from models import ScrapeRequest, ScrapeResponse, ErrorResponse, HealthResponse
from config import get_settings
from utils import logger

# Initialize FastAPI app
app = FastAPI(
    title="Dynamic Web Scraper API",
    description="AI-powered web scraping service that adapts to design changes",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
from middleware.logging import log_requests
app.middleware("http")(log_requests)

settings = get_settings()


@app.get("/", tags=["General"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Dynamic Web Scraper API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    
    # Check Redis connection
    redis_connected = False
    try:
        from utils.cache import check_redis_connection
        redis_connected = await check_redis_connection()
    except Exception as e:
        logger.warning(f"Redis health check failed: {e}")
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        redis_connected=redis_connected
    )


@app.post("/analyze", response_model=ScrapeResponse, tags=["Scraping"])
async def analyze_page(request: ScrapeRequest):
    """
    Analyze a web page and extract structured data
    
    This endpoint uses AI-powered extraction to dynamically identify and extract
    common fields like title, price, stock status, descriptions, etc.
    """
    
    import time
    from scraper.scraper import WebScraper
    from utils.cache import cache_manager
    
    start_time = time.time()
    url_str = str(request.url)
    
    try:
        logger.info(f"Starting scrape for URL: {url_str}")
        
        # Check cache first (unless force_refresh is True)
        cached_result = None
        if not request.force_refresh:
            cached_result = await cache_manager.get(
                url_str,
                request.strategy.value,
                request.custom_fields
            )
        
        if cached_result:
            logger.info("Returning cached result")
            return ScrapeResponse(**cached_result)
        
        # Perform fresh scrape
        async with WebScraper() as scraper:
            extracted_fields = await scraper.scrape_with_retry(
                url_str,
                request.strategy,
                request.custom_fields
            )
        
        # Calculate extraction time
        extraction_time_ms = int((time.time() - start_time) * 1000)
        
        # Prepare response
        response_data = {
            "url": url_str,
            "title": extracted_fields.get("title").value if "title" in extracted_fields else None,
            "extracted_data": {
                name: field.dict() for name, field in extracted_fields.items()
            },
            "metadata": {
                "strategy_used": request.strategy.value,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "total_fields": len(extracted_fields)
            },
            "cached": False,
            "extraction_time_ms": extraction_time_ms
        }
        
        # Cache the result
        await cache_manager.set(
            url_str,
            request.strategy.value,
            response_data,
            request.custom_fields
        )
        
        logger.info(f"Scraping completed in {extraction_time_ms}ms")
        
        return ScrapeResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error scraping {url_str}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping failed: {str(e)}"
        )


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    from utils.cache import cache_manager
    
    logger.info("Starting up Dynamic Web Scraper API...")
    
    # Connect to Redis
    await cache_manager.connect()
    
    logger.info("API ready to serve requests")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    from utils.cache import cache_manager
    
    logger.info("Shutting down...")
    
    # Close Redis connection
    await cache_manager.close()
    
    logger.info("Shutdown complete")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
