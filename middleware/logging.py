"""
Simple middleware for request logging and monitoring
"""

from fastapi import Request
import time
from utils import logger


async def log_requests(request: Request, call_next):
    """Log incoming requests and response times"""
    
    start_time = time.time()
    
    # Log request
    logger.info(f"→ {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration_ms = int((time.time() - start_time) * 1000)
    
    # Log response
    logger.info(f"← {request.method} {request.url.path} - {response.status_code} ({duration_ms}ms)")
    
    # Add custom header with processing time
    response.headers["X-Process-Time"] = str(duration_ms)
    
    return response
