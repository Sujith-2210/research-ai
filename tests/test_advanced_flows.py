import asyncio
import os
import sys
import logging

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from google import genai
from src.utils.config import Config
from src.utils.logging_config import setup_logging
from src.agents.orchestrator import OrchestratorAgent
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

async def test_advanced_flows():
    logger.info("Starting Advanced Flows Test...")
    
    Config.MODEL_NAME = "gemini-2.0-flash-exp"
    Config.validate()
    client = genai.Client(api_key=Config.GOOGLE_API_KEY)
    memory_service = MemoryBankService(client)
    session_service = SessionService()
    orchestrator = OrchestratorAgent(client, memory_service, session_service)
    
    # Test 1: Parallel Research
    logger.info("\n--- Testing Parallel Research ---")
    query_parallel = "parallel_research: Future of Renewable Energy"
    response_parallel = await orchestrator.process_query(query_parallel)
    logger.info(f"Parallel Research Result Type: {response_parallel.get('type')}")
    logger.info(f"Summary Length: {len(response_parallel.get('summary', ''))}")
    
    # Test 2: Loop-based Refinement
    logger.info("\n--- Testing Loop-based Refinement ---")
    query_loop = "loop_refinement: Explain Quantum Entanglement simply"
    response_loop = await orchestrator.process_query(query_loop)
    logger.info(f"Loop Refinement Result Type: {response_loop.get('type')}")
    logger.info(f"Summary Length: {len(response_loop.get('summary', ''))}")

if __name__ == "__main__":
    asyncio.run(test_advanced_flows())
