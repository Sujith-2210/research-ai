import logging
import requests
from bs4 import BeautifulSoup
from google.genai import types

logger = logging.getLogger(__name__)

class WebScraperTool:
    def __init__(self):
        self.name = "web_scraper"
        self.description = "Extracts text content from a given URL."

    def scrape_url(self, url: str) -> str:
        """
        Scrapes the content of a URL and returns the text.
        """
        logger.info(f"Scraping URL: {url}")
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer"]):
                script.decompose()
                
            text = soup.get_text(separator='\n')
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text[:10000] # Limit content length
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return f"Error scraping URL: {str(e)}"

    def as_tool(self):
        return types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name=self.name,
                    description=self.description,
                    parameters={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "The URL to scrape."
                            }
                        },
                        "required": ["url"]
                    }
                )
            ]
        )
