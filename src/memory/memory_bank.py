import os
import json
import logging
from google import genai
from google.genai import types
from src.utils.config import Config

logger = logging.getLogger(__name__)

class MemoryBankService:
    def __init__(self, client: genai.Client):
        self.client = client
        self.memory_bank_id = "research_kb_001"
        self.storage_path = os.path.join(os.path.dirname(__file__), '../../data/knowledge_base/knowledge.json')
        self._ensure_storage()

    def _ensure_storage(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, 'w') as f:
                json.dump([], f)

    async def create_memory_bank(self, bank_id: str = None):
        """
        Creates a new memory bank if it doesn't exist.
        """
        pass 

    async def store_knowledge(self, content: str, metadata: dict):
        """
        Stores knowledge in the local JSON file.
        """
        try:
            entry = {
                "content": content,
                "metadata": metadata,
                "timestamp": str(os.path.getmtime(self.storage_path)) if os.path.exists(self.storage_path) else "new"
            }
            
            with open(self.storage_path, 'r+') as f:
                data = json.load(f)
                data.append(entry)
                f.seek(0)
                json.dump(data, f, indent=2)
            
            logger.info(f"Stored knowledge: {metadata.get('topic', 'Unknown Topic')}")
            return True
        except Exception as e:
            logger.error(f"Error storing knowledge: {e}")
            return False

    async def search_knowledge(self, query: str, top_k: int = 5):
        """
        Searches for knowledge in the local JSON file (simple keyword match).
        """
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
            
            # Simple keyword search
            results = []
            query_lower = query.lower()
            for item in data:
                if query_lower in item['content'].lower() or query_lower in str(item['metadata']).lower():
                    results.append(item['content'])
            
            logger.info(f"Found {len(results)} results for: {query}")
            return results[:top_k]
        except Exception as e:
            logger.error(f"Error searching knowledge: {e}")
            return []
