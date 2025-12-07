"""
HTTP client utilities with retry logic and error handling.
"""

import asyncio
from typing import Any, Dict, Optional
import httpx
from functools import wraps

from .logger import get_logger

logger = get_logger("http_client")


class HTTPClientError(Exception):
    """Custom exception for HTTP client errors."""
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def retry_async(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Decorator for async functions with retry logic.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each retry
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except (httpx.RequestError, httpx.HTTPStatusError) as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                            f"Retrying in {current_delay:.1f}s..."
                        )
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(f"All {max_retries + 1} attempts failed: {e}")
            
            raise HTTPClientError(
                f"Request failed after {max_retries + 1} attempts: {last_exception}"
            )
        return wrapper
    return decorator


class AsyncHTTPClient:
    """
    Async HTTP client with built-in retry logic and error handling.
    """
    
    def __init__(
        self,
        base_url: str = "",
        timeout: float = 30.0,
        headers: Optional[Dict[str, str]] = None
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = headers or {}
    
    def _build_url(self, endpoint: str) -> str:
        """Build full URL from endpoint."""
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"
    
    @retry_async(max_retries=3, delay=1.0)
    async def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Perform GET request.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            headers: Additional headers
        
        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        merged_headers = {**self.headers, **(headers or {})}
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params, headers=merged_headers)
            response.raise_for_status()
            return response.json()
    
    @retry_async(max_retries=3, delay=1.0)
    async def post(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Perform POST request.
        
        Args:
            endpoint: API endpoint
            json_data: JSON body
            data: Form data
            headers: Additional headers
        
        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        merged_headers = {**self.headers, **(headers or {})}
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                json=json_data,
                data=data,
                headers=merged_headers
            )
            response.raise_for_status()
            return response.json()
    
    async def get_bytes(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        Perform GET request and return raw bytes (for downloading files).
        
        Args:
            endpoint: API endpoint or full URL
            params: Query parameters
        
        Returns:
            Raw bytes response
        """
        url = self._build_url(endpoint)
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            return response.content

