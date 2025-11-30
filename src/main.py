import asyncio
import os
import logging
from google import genai
from src.utils.config import Config
from src.utils.logging_config import setup_logging
from src.agents.orchestrator import OrchestratorAgent
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService

async def main():
    # Setup
    setup_logging()
    logger = logging.getLogger("Main")
    
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return

    client = genai.Client(api_key=Config.GOOGLE_API_KEY)
    
    # Initialize services
    memory_service = MemoryBankService(client)
    session_service = SessionService()
    
    # Create orchestrator
    orchestrator = OrchestratorAgent(
        client=client,
        memory_service=memory_service,
        session_service=session_service
    )
    
    print("\n🎓 Smart Research & Learning Assistant Initialized")
    print("--------------------------------------------------")
    
    while True:
        try:
            user_input = input("\nEnter your query (or 'quit' to exit): ").strip()
            if user_input.lower() in ['quit', 'exit']:
                break
                
            if not user_input:
                continue
                
            print("\nProcessing... (this may take a moment)")
            result = await orchestrator.process_query(user_input)
            
            if result.get("type") == "research_result":
                print("\n--- Research Summary ---")
                print(result.get("summary"))
                print("\n--- Key Points ---")
                for point in result.get("key_points", []):
                    print(f"- {point}")
                print(f"\n(Based on {result.get('sources')} sources)")
                
            elif result.get("type") == "quiz":
                print("\n--- Quiz ---")
                for i, q in enumerate(result.get("data", {}).get("questions", [])):
                    print(f"\nQ{i+1}: {q.get('question')}")
                    for opt in q.get('options', []):
                        print(f"  - {opt}")
                    print(f"Answer: {q.get('answer')}") # Showing answer for demo purposes
                    
            else:
                print(result)
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"An error occurred: {e}")
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())
