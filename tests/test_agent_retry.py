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

class MockAgent:
    def __init__(self):
        self.calls = 0

    @async_retry(max_retries=2, initial_delay=0.1, backoff_factor=2.0, exceptions=(MockRateLimitError,))
    async def do_work(self):
        self.calls += 1
        logger.info(f"Agent call {self.calls}")
        if self.calls <= 2:
            logger.info("Simulating failure")
            raise MockRateLimitError("Rate limit exceeded")
        logger.info("Success!")
        return "Success"

async def main():
    agent = MockAgent()
    try:
        result = await agent.do_work()
        print(f"Result: {result}")
    except Exception as e:
        print(f"Test failed with error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
