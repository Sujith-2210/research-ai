import asyncio
import os
import sys
import logging
import time
import json

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from google import genai
from src.utils.config import Config
from src.utils.logging_config import setup_logging
from src.agents.orchestrator import OrchestratorAgent
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

TEST_QUERIES = [
    {
        "query": "What is the capital of Japan?",
        "type": "simple_fact",
        "expected_keywords": ["Tokyo"]
    },
    {
        "query": "Explain the difference between machine learning and deep learning.",
        "type": "complex_concept",
        "expected_keywords": ["subset", "neural networks", "layers", "data"]
    },
    {
        "query": "Who won the Nobel Prize in Physics in 2024?",
        "type": "recent_event",
        "expected_keywords": ["Hinton", "Hopfield"] # Assuming 2024 winners based on recent news or mock
    }
]

async def evaluate_agent():
    logger.info("Starting Agent Evaluation...")
    
    Config.validate()
    client = genai.Client(api_key=Config.GOOGLE_API_KEY)
    memory_service = MemoryBankService(client)
    session_service = SessionService()
    orchestrator = OrchestratorAgent(client, memory_service, session_service)
    
    results = []
    
    for test_case in TEST_QUERIES:
        query = test_case["query"]
        logger.info(f"Evaluating: {query}")
        
        start_time = time.time()
        try:
            response = await orchestrator.process_query(query)
            duration = time.time() - start_time
            
            # Check success
            success = False
            summary = "No summary available"
            if response.get("type") == "research_result":
                summary = response.get("summary", "").lower()
                # Simple keyword check
                if any(kw.lower() in summary for kw in test_case["expected_keywords"]):
                    success = True
            

            results.append({
                "query": query,
                "type": test_case["type"],
                "duration": round(duration, 2),
                "success": success,
                "response_length": len(str(response)),
                "summary": summary,
                "full_response": str(response)
            })
            
            logger.info("Waiting 35s to respect rate limits...")
            time.sleep(35)
            
        except Exception as e:
            logger.error(f"Error processing {query}: {e}")
            results.append({
                "query": query,
                "type": test_case["type"],
                "duration": 0,
                "success": False,
                "error": str(e)
            })
            
    # Generate Report
    print("\n" + "="*50)
    print("📊 EVALUATION REPORT")
    print("="*50)
    
    total = len(results)
    passed = sum(1 for r in results if r["success"])
    avg_duration = sum(r["duration"] for r in results) / total if total > 0 else 0
    
    print(f"Total Queries: {total}")
    print(f"Success Rate:  {passed}/{total} ({passed/total*100:.1f}%)")
    print(f"Avg Latency:   {avg_duration:.2f}s")
    print("-" * 50)
    
    for r in results:
        status = "✅ PASS" if r["success"] else "❌ FAIL"
        print(f"{status} | {r['type']:<15} | {r['duration']}s | {r['query']}")
        if not r["success"] and "error" in r:
            print(f"   Error: {r['error']}")
            
    # Save results to JSON
    with open("evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)
        
    logger.info("Evaluation complete. Results saved to evaluation_results.json")

if __name__ == "__main__":
    asyncio.run(evaluate_agent())
