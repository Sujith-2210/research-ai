# Smart Research Assistant - Submission Demo
# ==========================================
# This notebook demonstrates the core capabilities of the Smart Research Assistant.

# Setup
import os
import sys
import asyncio
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))

from src.utils.config import Config
from src.agents.orchestrator import OrchestratorAgent
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService
from google import genai

# Load Env
load_dotenv()
Config.validate()

# Initialize System
print("Initializing Agents...")
client = genai.Client(api_key=Config.GOOGLE_API_KEY)
memory_service = MemoryBankService(client)
session_service = SessionService()
orchestrator = OrchestratorAgent(client, memory_service, session_service)
print("System Initialized!")

# Demo 1: Standard Research
# -------------------------
query = "What are the latest advancements in Solid State Batteries?"
print(f"\nRunning Research on: {query}")
result = asyncio.run(orchestrator.process_query(query))
print("\n--- Research Result ---")
print(result.get('summary'))

# Demo 2: Quiz Generation
# -----------------------
print(f"\nGenerating Quiz for: {query}")
quiz_query = f"quiz: {query}"
quiz_result = asyncio.run(orchestrator.process_query(quiz_query))
print("\n--- Quiz ---")
for q in quiz_result.get('data', {}).get('questions', []):
    print(f"Q: {q.get('question')}")
    print(f"A: {q.get('answer')}")

# Demo 3: Knowledge Graph Stats
# -----------------------------
print("\n--- Knowledge Graph Stats ---")
graph = orchestrator.knowledge_manager.graph_tool.graph
print(f"Nodes: {len(graph.nodes)}")
print(f"Edges: {len(graph.edges)}")
