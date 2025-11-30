import logging
import json
from google import genai
from google.genai import types
from src.utils.config import Config

logger = logging.getLogger(__name__)

from src.utils.retry import async_retry

class SynthesisAgent:
    def __init__(self, client: genai.Client):
        self.client = client
        self.model = Config.MODEL_NAME

    @async_retry(max_retries=3, initial_delay=2.0, backoff_factor=2.0)
    async def synthesize(self, research_results: str, topic: str):
        """
        Synthesizes research results into a comprehensive summary.
        """
        logger.info(f"Synthesis Agent processing results for: {topic}")

        system_instruction = """
        You are a Synthesis Agent. Your goal is to analyze research findings and create a comprehensive summary.
        Identify key themes, contradictions, and important facts.
        Ensure all claims are supported by the provided research.
        Format the output as a structured JSON with 'summary', 'key_points', and 'themes'.
        """

        prompt = f"""
        Topic: {topic}
        
        Research Results:
        {research_results}
        
        Please synthesize these findings.
        """

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json"
            )
        )
        
        return json.loads(response.text)
