import redis.asyncio as redis
from typing import Optional, Any
import json
import hashlib

from config import get_settings
from utils import logger


class CacheManager:
    """Redis cache manager for scraping results"""
    
    def __init__(self):
        self.settings = get_settings()
        self._redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis"""
        if not self.settings.enable_cache:
            logger.info("Cache is disabled")
            return
        
        try:
            self._redis = redis.Redis(
                host=self.settings.redis_host,
                port=self.settings.redis_port,
                db=self.settings.redis_db,
                password=self.settings.redis_password if self.settings.redis_password else None,
                decode_responses=True
            )
            # Test connection
            await self._redis.ping()
            logger.info(f"Connected to Redis at {self.settings.redis_host}:{self.settings.redis_port}")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Cache will be disabled.")
            self._redis = None
    
    async def close(self):
        """Close Redis connection"""
        if self._redis:
            await self._redis.close()
            logger.info("Redis connection closed")
    
    def _generate_cache_key(self, url: str, strategy: str, custom_fields: Optional[list] = None) -> str:
        """Generate cache key from URL and parameters"""
        # Create unique key based on URL, strategy, and custom fields
        key_data = {
            "url": url,
            "strategy": strategy,
            "custom_fields": [f.dict() for f in custom_fields] if custom_fields else []
        }
        key_string = json.dumps(key_data, sort_keys=True)
        key_hash = hashlib.md5(key_string.encode()).hexdigest()
        return f"scrape:{key_hash}"
    
    async def get(self, url: str, strategy: str, custom_fields: Optional[list] = None) -> Optional[dict]:
        """Get cached result"""
        if not self._redis or not self.settings.enable_cache:
            return None
        
        try:
            cache_key = self._generate_cache_key(url, strategy, custom_fields)
            cached_data = await self._redis.get(cache_key)
            
            if cached_data:
                logger.info(f"Cache HIT for {url}")
                return json.loads(cached_data)
            
            logger.info(f"Cache MISS for {url}")
            return None
            
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(
        self,
        url: str,
        strategy: str,
        data: dict,
        custom_fields: Optional[list] = None,
        ttl: Optional[int] = None
    ):
        """Set cache value"""
        if not self._redis or not self.settings.enable_cache:
            return
        
        try:
            cache_key = self._generate_cache_key(url, strategy, custom_fields)
            ttl = ttl or self.settings.cache_ttl
            
            await self._redis.setex(
                cache_key,
                ttl,
                json.dumps(data)
            )
            
            logger.info(f"Cached result for {url} (TTL: {ttl}s)")
            
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    async def delete(self, url: str, strategy: str, custom_fields: Optional[list] = None):
        """Delete cached value"""
        if not self._redis or not self.settings.enable_cache:
            return
        
        try:
            cache_key = self._generate_cache_key(url, strategy, custom_fields)
            await self._redis.delete(cache_key)
            logger.info(f"Deleted cache for {url}")
            
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
    
    async def clear_all(self):
        """Clear all cache entries (use with caution)"""
        if not self._redis:
            return
        
        try:
            # Get all keys matching our pattern
            keys = []
            async for key in self._redis.scan_iter("scrape:*"):
                keys.append(key)
            
            if keys:
                await self._redis.delete(*keys)
                logger.info(f"Cleared {len(keys)} cache entries")
            
        except Exception as e:
            logger.error(f"Cache clear error: {e}")


# Global cache instance
cache_manager = CacheManager()


async def check_redis_connection() -> bool:
    """Check if Redis is connected"""
    if cache_manager._redis:
        try:
            await cache_manager._redis.ping()
            return True
        except:
            return False
    return False
