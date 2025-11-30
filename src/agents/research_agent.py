import logging
from google import genai
from google.genai import types
from src.utils.config import Config

logger = logging.getLogger(__name__)

from src.tools.web_scraper import WebScraperTool
from src.tools.pdf_parser import PDFParserTool
from src.utils.retry import async_retry

class ResearchAgent:
    def __init__(self, client: genai.Client):
        self.client = client
        self.model = Config.MODEL_NAME
        self.web_scraper = WebScraperTool()
        self.pdf_parser = PDFParserTool()

    @async_retry(max_retries=3, initial_delay=2.0, backoff_factor=2.0)
    async def research(self, topic: str):
        """
        Performs research on a given topic using Google Search and custom tools.
        """
        logger.info(f"Research Agent starting research on: {topic}")

        # Define the Google Search tool
        google_search_tool = types.Tool(
            google_search=types.GoogleSearch()
        )

        # Gemini 2.5 Pro/Flash-Lite Split Execution Strategy
        if "gemini-2.5-pro" in self.model or "gemini-2.5-flash-lite" in self.model:
            logger.info(f"Using {self.model} - Executing Split Strategy (Search -> Scrape)")
            
            # Step 1: Google Search
            search_prompt = f"Search for the following topic and provide a summary of the top 3 most relevant sources with their URLs: {topic}"
            search_response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=search_prompt,
                config=types.GenerateContentConfig(
                    tools=[google_search_tool],
                    response_modalities=["TEXT"],
                    temperature=0.3
                )
            )
            
            # Step 2: Extract URLs (Simple heuristic for now)
            import re
            urls = re.findall(r'https?://[^\s<>")\]]+', search_response.text)
            unique_urls = list(set(urls))[:2] # Limit to top 2 to save time/tokens
            
            scraped_content = []
            for url in unique_urls:
                if url.endswith('.pdf'):
                    content = self.pdf_parser.parse_pdf(url)
                    scraped_content.append(f"--- Content from {url} ---\n{content[:2000]}...")
                else:
                    content = self.web_scraper.scrape_url(url)
                    scraped_content.append(f"--- Content from {url} ---\n{content[:2000]}...")
            
            # Step 3: Synthesize Search + Scraped Content
            final_prompt = f"""
            Topic: {topic}
            
            Google Search Summary:
            {search_response.text}
            
            Detailed Content from Top Sources:
            {chr(10).join(scraped_content)}
            
            Synthesize all this information into a comprehensive answer.
            """
            
            # Return a new response object (mocking the structure if needed, or just text)
            # For consistency, we generate a final response using the model without tools
            final_response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=final_prompt
            )
            return final_response

        else:
            # Standard execution for other models
            tools = [
                google_search_tool, 
                self.web_scraper.as_tool(), 
                self.pdf_parser.as_tool()
            ]
            system_instruction = """
            You are a Research Agent. Your goal is to gather comprehensive and accurate information on the user's topic.
            Use Google Search to find relevant information.
            Use the 'web_scraper' tool to extract content from promising URLs found in search results.
            Use the 'pdf_parser' tool to extract content from PDF URLs.
            Synthesize the search results into a clear and concise summary.
            Always cite your sources with their URLs.
            """

            prompt = f"Research the following topic: {topic}"

            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=tools,
                    response_modalities=["TEXT"],
                    system_instruction=system_instruction,
                    temperature=0.3
                )
            )
            return response
        
        # In a real scenario, we might want to return structured data (sources, key points)
        # For now, we return the text response which includes the grounding metadata
        return response
