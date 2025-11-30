import logging
import json
import os
import networkx as nx
from google.genai import types

logger = logging.getLogger(__name__)

class KnowledgeGraphTool:
    def __init__(self):
        self.name = "knowledge_graph"
        self.description = "Manages a knowledge graph of concepts and relationships."
        self.storage_path = os.path.join(os.path.dirname(__file__), '../../data/knowledge_base/graph.json')
        self._ensure_storage()
        self.load_graph()

    def _ensure_storage(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)

    def save_graph(self):
        """Saves the graph to a JSON file."""
        data = nx.node_link_data(self.graph)
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info("Graph saved to disk.")

    def load_graph(self):
        """Loads the graph from a JSON file."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                self.graph = nx.node_link_graph(data)
                logger.info(f"Graph loaded with {self.graph.number_of_nodes()} nodes.")
            except Exception as e:
                logger.error(f"Error loading graph: {e}")
                self.graph = nx.DiGraph()
        else:
            self.graph = nx.DiGraph()

    def add_node(self, node_id: str, attributes: dict):
        """
        Adds a node to the knowledge graph.
        """
        self.graph.add_node(node_id, **attributes)
        logger.info(f"Added node: {node_id}")
        self.save_graph()

    def add_edge(self, source: str, target: str, relationship: str):
        """
        Adds an edge (relationship) between two nodes.
        """
        self.graph.add_edge(source, target, relationship=relationship)
        logger.info(f"Added edge: {source} -> {target} ({relationship})")
        self.save_graph()

    def get_subgraph(self, node_id: str, depth: int = 1):
        """
        Retrieves a subgraph centered around a node.
        """
        if node_id not in self.graph:
            return {}
        
        nodes = list(nx.bfs_tree(self.graph, node_id, depth_limit=depth))
        subgraph = self.graph.subgraph(nodes)
        return nx.node_link_data(subgraph)

    def as_tool(self):
        return types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name="add_knowledge_node",
                    description="Adds a concept to the knowledge graph.",
                    parameters={
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "type": {"type": "string"},
                            "description": {"type": "string"}
                        },
                        "required": ["id", "type"]
                    }
                ),
                types.FunctionDeclaration(
                    name="add_knowledge_relationship",
                    description="Adds a relationship between two concepts.",
                    parameters={
                        "type": "object",
                        "properties": {
                            "source": {"type": "string"},
                            "target": {"type": "string"},
                            "relationship": {"type": "string"}
                        },
                        "required": ["source", "target", "relationship"]
                    }
                )
            ]
        )
