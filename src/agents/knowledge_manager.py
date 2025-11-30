import logging
from src.memory.memory_bank import MemoryBankService

from src.tools.knowledge_graph import KnowledgeGraphTool

logger = logging.getLogger(__name__)

class KnowledgeManager:
    def __init__(self, memory_service: MemoryBankService):
        self.memory_service = memory_service
        self.graph_tool = KnowledgeGraphTool()

    async def store_synthesis(self, synthesis_result: dict, topic: str):
        """
        Stores synthesized research into the memory bank and knowledge graph.
        """
        logger.info(f"Knowledge Manager storing synthesis for: {topic}")
        
        # 1. Store in Memory Bank (Document Store)
        content = f"Topic: {topic}\nSummary: {synthesis_result.get('summary', '')}\n"
        content += f"Key Points: {synthesis_result.get('key_points', [])}"
        
        metadata = {
            "topic": topic,
            "type": "research_synthesis"
        }
        
        await self.memory_service.store_knowledge(content, metadata)
        
        # 2. Update Knowledge Graph
        try:
            # Add main topic node
            self.graph_tool.add_node(topic, {"type": "topic", "description": "Research Topic"})
            
            # Add key points as nodes and link to topic
            key_points = synthesis_result.get('key_points', [])
            for point in key_points:
                point_text = point.get('point') if isinstance(point, dict) else str(point)
                # Simple heuristic: use first 50 chars as ID
                point_id = point_text[:50] + "..." if len(point_text) > 50 else point_text
                
                self.graph_tool.add_node(point_id, {"type": "key_point", "full_text": point_text})
                self.graph_tool.add_edge(topic, point_id, "has_finding")
                
            # Add themes if available
            themes = synthesis_result.get('themes', [])
            for theme in themes:
                theme_name = theme.get('theme') if isinstance(theme, dict) else str(theme)
                self.graph_tool.add_node(theme_name, {"type": "theme"})
                self.graph_tool.add_edge(topic, theme_name, "relates_to")
                
        except Exception as e:
            logger.error(f"Error updating knowledge graph: {e}")
            
        return True

    async def retrieve_knowledge(self, query: str):
        """
        Retrieves relevant knowledge for a query.
        """
        return await self.memory_service.search_knowledge(query)
