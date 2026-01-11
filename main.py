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
    
    start_time = time.time()
    
    try:
        logger.info(f"Starting scrape for URL: {request.url}")
        
        # TODO: Implement scraping logic
        # This is a placeholder response
        raise HTTPException(
            status_code=501,
            detail="Scraping logic not yet implemented"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error scraping {request.url}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
