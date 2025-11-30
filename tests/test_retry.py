import asyncio
import logging
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.retry import async_retry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mock exception with code 429
class MockRateLimitError(Exception):
    def __init__(self, message):
        self.code = 429
        super().__init__(message)

# Test function
@async_retry(max_retries=2, initial_delay=0.1, backoff_factor=2.0, exceptions=(MockRateLimitError,))
async def test_retry_logic():
    logger.info("Executing test function...")
    # Simulate failure
    if not hasattr(test_retry_logic, "calls"):
        test_retry_logic.calls = 0
    
    test_retry_logic.calls += 1
    
    if test_retry_logic.calls <= 2:
        logger.info(f"Simulating failure attempt {test_retry_logic.calls}")
        raise MockRateLimitError("Rate limit exceeded")
    
    logger.info("Success!")
    return "Success"

async def main():
    try:
        result = await test_retry_logic()
        print(f"Result: {result}")
    except Exception as e:
        print(f"Test failed with error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
