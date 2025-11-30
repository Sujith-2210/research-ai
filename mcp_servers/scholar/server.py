import json
import logging
import sys
from typing import Any, Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("scholar_mcp")

class ScholarMCPServer:
    def __init__(self):
        self.name = "scholar-mcp"
        self.version = "0.1.0"

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "search_papers",
                "description": "Search for academic papers on Google Scholar.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"},
                        "limit": {"type": "integer", "description": "Number of results to return", "default": 5}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "get_paper_details",
                "description": "Get detailed information about a specific paper.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "paper_title": {"type": "string", "description": "Title of the paper to look up"}
                    },
                    "required": ["paper_title"]
                }
            }
        ]

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if name == "search_papers":
            return self.search_papers(arguments.get("query"), arguments.get("limit", 5))
        elif name == "get_paper_details":
            return self.get_paper_details(arguments.get("paper_title"))
        else:
            raise ValueError(f"Unknown tool: {name}")

    def search_papers(self, query: str, limit: int) -> Dict[str, Any]:
        logger.info(f"Searching papers for: {query}")
        try:
            # Try importing scholarly
            from scholarly import scholarly
            
            search_query = scholarly.search_pubs(query)
            results = []
            for i, pub in enumerate(search_query):
                if i >= limit:
                    break
                results.append({
                    "title": pub.get('bib', {}).get('title'),
                    "author": pub.get('bib', {}).get('author'),
                    "year": pub.get('bib', {}).get('pub_year'),
                    "abstract": pub.get('bib', {}).get('abstract', 'No abstract available'),
                    "url": pub.get('pub_url', 'No URL available')
                })
            return {"content": [{"type": "text", "text": json.dumps(results, indent=2)}]}
            
        except ImportError:
            logger.warning("scholarly not installed. Returning mock data.")
            return {"content": [{"type": "text", "text": json.dumps([
                {
                    "title": f"Mock Paper on {query}",
                    "author": ["Jane Doe", "John Smith"],
                    "year": "2024",
                    "abstract": f"This is a simulated abstract for a paper about {query}.",
                    "url": "https://example.com/paper.pdf"
                }
            ], indent=2)}]}
        except Exception as e:
            logger.error(f"Error searching papers: {e}")
            return {"content": [{"type": "text", "text": f"Error: {str(e)}"}]}

    def get_paper_details(self, paper_title: str) -> Dict[str, Any]:
        logger.info(f"Getting details for: {paper_title}")
        # Mock implementation for now as scholarly search is usually enough
        return {"content": [{"type": "text", "text": json.dumps({
            "title": paper_title,
            "details": "Detailed metadata would go here."
        }, indent=2)}]}

    def run(self):
        # Simple stdio loop for MCP
        # In a real implementation, this would handle JSON-RPC messages
        logger.info(f"Starting {self.name} v{self.version}")
        # For this demo, we just print the tools and exit, or wait for input
        # This is a placeholder for the actual MCP protocol loop
        print(json.dumps({"tools": self.list_tools()}, indent=2))

if __name__ == "__main__":
    server = ScholarMCPServer()
    server.run()
