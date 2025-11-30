import asyncio
import logging
import functools
import random

logger = logging.getLogger(__name__)

def async_retry(max_retries: int = 3, initial_delay: float = 1.0, backoff_factor: float = 2.0, exceptions: tuple = (Exception,)):
    """
    Decorator for async functions to retry on exception with exponential backoff.
    
    Args:
        max_retries: Maximum number of retries.
        initial_delay: Initial delay in seconds.
        backoff_factor: Multiplier for delay after each failure.
        exceptions: Tuple of exceptions to catch and retry on.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    # Check for 429 specifically in the error message or code if available
                    is_rate_limit = "429" in str(e) or (hasattr(e, "code") and e.code == 429)
                    
                    if attempt < max_retries:
                        # If it's a rate limit, maybe wait a bit longer or use the delay
                        retry_delay = delay * (1 + random.random() * 0.1) # Add jitter
                        
                        logger.warning(f"Attempt {attempt + 1}/{max_retries + 1} failed for {func.__name__}: {e}. Retrying in {retry_delay:.2f}s...")
                        await asyncio.sleep(retry_delay)
                        delay *= backoff_factor
                    else:
                        logger.error(f"All {max_retries + 1} attempts failed for {func.__name__}. Last error: {e}")
            
            raise last_exception
            
        return wrapper
    return decorator
