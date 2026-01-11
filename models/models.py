from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ExtractionStrategy(str, Enum):
    """Strategy for data extraction"""
    VISION = "vision"
    HTML = "html"
    HYBRID = "hybrid"


class FieldDefinition(BaseModel):
    """Custom field definition for extraction"""
    name: str = Field(..., description="Name of the field to extract")
    description: str = Field(..., description="Description to help AI identify this field")
    required: bool = Field(default=False, description="Whether this field is required")


class ScrapeRequest(BaseModel):
    """Request model for scraping endpoint"""
    url: HttpUrl = Field(..., description="URL of the page to scrape")
    strategy: ExtractionStrategy = Field(
        default=ExtractionStrategy.HYBRID,
        description="Extraction strategy to use"
    )
    custom_fields: Optional[List[FieldDefinition]] = Field(
        default=None,
        description="Custom fields to extract in addition to defaults"
    )
    force_refresh: bool = Field(
        default=False,
        description="Skip cache and force fresh scrape"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.example.com/product-page",
                "strategy": "hybrid",
                "custom_fields": [
                    {
                        "name": "warranty",
                        "description": "Product warranty information",
                        "required": False
                    }
                ],
                "force_refresh": False
            }
        }


class ExtractedField(BaseModel):
    """Single extracted field with confidence score"""
    name: str
    value: Any
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score 0-1")
    source: str = Field(description="Source of extraction: vision, html, or merged")


class ScrapeResponse(BaseModel):
    """Response model for successful scraping"""
    url: str
    title: Optional[str] = None
    extracted_data: Dict[str, ExtractedField]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    cached: bool = Field(default=False, description="Whether result was from cache")
    extraction_time_ms: int = Field(description="Time taken for extraction in milliseconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.example.com/product",
                "title": "Example Product",
                "extracted_data": {
                    "price": {
                        "name": "price",
                        "value": "99.99",
                        "confidence": 0.95,
                        "source": "hybrid"
                    },
                    "stock": {
                        "name": "stock",
                        "value": "In Stock",
                        "confidence": 0.88,
                        "source": "vision"
                    }
                },
                "metadata": {
                    "strategy_used": "hybrid",
                    "timestamp": "2026-01-11T12:00:00"
                },
                "cached": False,
                "extraction_time_ms": 2450
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    url: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Scraping failed",
                "detail": "Timeout while loading page",
                "url": "https://www.example.com"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str = "1.0.0"
    redis_connected: bool
