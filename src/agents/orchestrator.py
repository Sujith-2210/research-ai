import logging
import asyncio
import json
from google import genai
from google.genai import types
from src.utils.config import Config
from src.agents.research_agent import ResearchAgent
from src.agents.synthesis_agent import SynthesisAgent
from src.agents.knowledge_manager import KnowledgeManager
from src.agents.quiz_generator import QuizGenerator
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService

from src.utils.retry import async_retry

logger = logging.getLogger(__name__)

class OrchestratorAgent:
    def __init__(self, client: genai.Client, memory_service: MemoryBankService, session_service: SessionService):
        self.client = client
        self.memory_service = memory_service
        self.session_service = session_service
        self.model = Config.MODEL_NAME
        
        # Initialize sub-agents
        self.research_agent = ResearchAgent(client)
        self.synthesis_agent = SynthesisAgent(client)
        self.knowledge_manager = KnowledgeManager(memory_service)
        self.quiz_generator = QuizGenerator(client, self.knowledge_manager)

    async def process_query(self, user_input: str, session_id: str = None):
        """
        Parses user input and routes to the appropriate workflow.
        """
        logger.info(f"Orchestrator processing query: {user_input}")
        
        if not session_id:
            session_id = await self.session_service.create_session("default_user")

        # 1. Classify Intent
        try:
            intent = await self._classify_intent(user_input)
        except Exception as e:
            logger.error(f"Error classifying intent after retries: {e}")
            return {"type": "error", "error": f"Failed to understand request: {e}"}
            
        logger.info(f"Identified intent: {intent}")

        # 2. Route based on intent
        if "quiz" in intent:
            return await self._handle_quiz_intent(user_input, session_id)
        elif "parallel_research" in intent:
            return await self._handle_parallel_research(user_input, session_id)
        elif "loop_refinement" in intent:
            return await self._handle_loop_refinement(user_input, session_id)
        else:
            # Default to research
            return await self._handle_research_intent(user_input, session_id)

    @async_retry(max_retries=3, initial_delay=1.0, backoff_factor=2.0)
    async def _classify_intent(self, user_input: str) -> str:
        """
        Classifies the user's intent using the LLM.
        """
        prompt = f"""
        Classify the following user input into one of these categories:
        - research: The user wants to learn about a topic, find information, or get a summary.
        - parallel_research: The user asks for a "comprehensive", "deep dive", or "detailed" research on a BROAD topic that can be split into sub-topics.
        - loop_refinement: The user asks for a "perfect", "refined", or "high quality" answer, or asks to "double check" the information.
        - quiz: The user wants to test their knowledge or take a quiz.
        
        User Input: "{user_input}"
        
        Return only the category name (lowercase).
        """
        
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt
        )
        return response.text.strip().lower()

    async def _handle_research_intent(self, user_input: str, session_id: str):
        """
        Handles the research workflow: Research -> Synthesis -> Knowledge Storage.
        """
        # Step 1: Research
        logger.info("Starting Research Phase...")
        try:
            research_results = await self.research_agent.research(user_input)
        except Exception as e:
            logger.error(f"Research failed after retries: {e}")
            return {"type": "error", "error": f"Research failed: {e}"}
        
        # Extract text from research response for synthesis
        research_text = research_results.text if hasattr(research_results, 'text') else str(research_results)
        
        # Step 2: Synthesis via A2A Protocol
        logger.info("Starting Synthesis Phase (A2A)...")
        try:
            # Define system instruction for synthesis
            system_instruction = """
            You are a Synthesis Agent. Your goal is to analyze research findings and create a comprehensive summary.
            Identify key themes, contradictions, and important facts.
            Ensure all claims are supported by the provided research.
            Format the output as a structured JSON with 'summary', 'key_points', and 'themes'.
            """
            
            # Check if model supports Live Connect (gemini-2.5-pro/flash-lite do not support bidiGenerateContent yet)
            if "gemini-2.5-pro" in self.model or "gemini-2.5-flash-lite" in self.model:
                logger.info("Using Gemini 2.5 Pro - Fallback to standard generate_content for Synthesis.")
                prompt = f"""
                Topic: {user_input}
                
                Research Results:
                {research_text}
                
                Please synthesize these findings into a JSON object.
                """
                
                response = await self.client.aio.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=["TEXT"],
                        system_instruction=system_instruction,
                        response_mime_type="application/json"
                    )
                )
                import json
                try:
                    cleaned_text = response.text.replace("```json", "").replace("```", "").strip()
                    synthesis_result = json.loads(cleaned_text)
                    logger.info("Synthesis JSON parsed successfully.")
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse synthesis JSON: {e}")
                    logger.debug(f"Raw response: {response.text}")
                    synthesis_result = {
                        "summary": response.text,
                        "key_points": [],
                        "themes": []
                    }
                
            else:
                # Use Live Connect for other models
                async with self.client.aio.live.connect(
                    model=self.model,
                    config=types.LiveConnectConfig(
                        response_modalities=["TEXT"],
                        system_instruction=system_instruction,
                    )
                ) as session:
                    prompt = f"""
                    Topic: {user_input}
                    
                    Research Results:
                    {research_text}
                    
                    Please synthesize these findings into a JSON object.
                    """
                    await session.send(prompt, end_of_turn=True)
                    
                    response_text = ""
                    async for response in session.receive():
                        if response.text:
                            response_text += response.text

                    # Parse JSON from response
                    import json
                    try:
                        # Clean up markdown code blocks if present
                        cleaned_text = response_text.replace("```json", "").replace("```", "").strip()
                        synthesis_result = json.loads(cleaned_text)
                    except json.JSONDecodeError:
                        logger.warning("Failed to parse JSON from synthesis, using raw text")
                        synthesis_result = {
                            "summary": response_text,
                            "key_points": ["Could not parse structured key points"],
                            "themes": []
                        }

        except Exception as e:
            logger.error(f"Synthesis failed after retries: {e}")
            return {"type": "error", "error": f"Synthesis failed: {e}"}
        
        # Step 3: Store Knowledge
        logger.info("Storing Knowledge...")
        try:
            await self.knowledge_manager.store_synthesis(synthesis_result, user_input)
        except Exception as e:
            logger.warning(f"Failed to store knowledge (non-critical): {e}")
        
        return {
            "type": "research_result",
            "summary": synthesis_result.get("summary"),
            "key_points": synthesis_result.get("key_points", []),
            "sources": len(research_results.candidates[0].grounding_metadata.grounding_chunks) if hasattr(research_results, 'candidates') and research_results.candidates and research_results.candidates[0].grounding_metadata else 0
        }

    async def _handle_quiz_intent(self, user_input: str, session_id: str):
        """
        Handles the quiz workflow.
        """
        # Extract topic from input (simplified)
        topic = user_input.replace("quiz", "").replace("about", "").strip()
        if not topic:
            topic = "general knowledge" # Fallback
            
        logger.info(f"Generating Quiz for topic: {topic}")
        quiz = await self.quiz_generator.generate_quiz(topic)
        
        return {
            "type": "quiz",
            "data": quiz
        }

    async def _handle_parallel_research(self, user_input: str, session_id: str):
        """
        Handles the parallel research workflow: Split -> Parallel Research -> Merge -> Synthesize.
        """
        logger.info("Starting Parallel Research Phase...")
        
        # Step 1: Generate Sub-topics
        subtopics = await self._generate_subtopics(user_input)
        logger.info(f"Generated subtopics: {subtopics}")
        
        # Step 2: Parallel Execution
        tasks = [self.research_agent.research(topic) for topic in subtopics]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Step 3: Aggregate Results
        aggregated_text = ""
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                logger.error(f"Research failed for subtopic {subtopics[i]}: {res}")
                continue
            text = res.text if hasattr(res, 'text') else str(res)
            aggregated_text += f"\n--- Results for {subtopics[i]} ---\n{text}\n"
            
        # Step 4: Synthesize
        return await self._synthesize_and_store(aggregated_text, user_input)

    async def _handle_loop_refinement(self, user_input: str, session_id: str):
        """
        Handles the loop-based refinement workflow: Research -> Synthesize -> Evaluate -> Refine (Loop).
        """
        logger.info("Starting Loop-based Refinement Phase...")
        
        current_query = user_input
        best_result = None
        
        for iteration in range(3): # Max 3 iterations
            logger.info(f"Iteration {iteration + 1}/3")
            
            # Standard Research & Synthesis
            research_results = await self.research_agent.research(current_query)
            research_text = research_results.text if hasattr(research_results, 'text') else str(research_results)
            synthesis_result = await self._synthesize_and_store(research_text, user_input)
            
            # Evaluate Quality
            quality_score, feedback = await self._evaluate_quality(synthesis_result.get("summary", ""), user_input)
            logger.info(f"Quality Score: {quality_score}, Feedback: {feedback}")
            
            if quality_score >= 8:
                logger.info("Quality sufficient. Returning result.")
                return synthesis_result
            
            # Refine Query for next iteration
            current_query = f"{user_input} - Focus on addressing: {feedback}"
            best_result = synthesis_result # Keep latest as best fallback
            
        logger.info("Max iterations reached. Returning best result.")
        return best_result

    async def _generate_subtopics(self, query: str) -> list[str]:
        """
        Generates 2-3 sub-topics for parallel research.
        """
        prompt = f"""
        Break down the following research topic into 2-3 distinct sub-topics for parallel research.
        Return ONLY a JSON list of strings.
        
        Topic: "{query}"
        """
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        try:
            return json.loads(response.text)
        except:
            return [query] # Fallback

    async def _evaluate_quality(self, summary: str, original_query: str) -> tuple[int, str]:
        """
        Evaluates the quality of the synthesis. Returns (score 1-10, feedback).
        """
        prompt = f"""
        Evaluate the quality of the following research summary based on the original query.
        Give a score from 1-10 and brief feedback on what is missing or unclear.
        Return JSON: {{"score": int, "feedback": "string"}}
        
        Original Query: "{original_query}"
        Summary: "{summary}"
        """
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        try:
            data = json.loads(response.text)
            return data.get("score", 5), data.get("feedback", "Unknown")
        except:
            return 5, "Failed to parse evaluation"

    async def _synthesize_and_store(self, research_text: str, user_input: str):
        """
        Helper to reuse synthesis logic.
        """
        # Reuse the logic from _handle_research_intent, refactored here for DRY
        # For now, I'll copy the core logic or call _handle_research_intent if possible, 
        # but _handle_research_intent does research internally. 
        # So I will duplicate the synthesis part here for clarity and speed, 
        # or better, refactor _handle_research_intent to use this.
        
        # Let's implement the synthesis part directly here to avoid large refactors
        logger.info("Synthesizing aggregated results...")
        
        system_instruction = """
        You are a Synthesis Agent. Analyze the provided research findings.
        Format output as JSON with 'summary', 'key_points', and 'themes'.
        """
        
        prompt = f"""
        Topic: {user_input}
        Research Results:
        {research_text}
        Please synthesize these findings into a JSON object.
        """
        
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=["TEXT"],
                    system_instruction=system_instruction,
                    response_mime_type="application/json"
                )
            )
            try:
                synthesis_result = json.loads(response.text)
            except:
                synthesis_result = {"summary": response.text, "key_points": [], "themes": []}
                
            # Store
            await self.knowledge_manager.store_synthesis(synthesis_result, user_input)
            
            return {
                "type": "research_result",
                "summary": synthesis_result.get("summary"),
                "key_points": synthesis_result.get("key_points", []),
                "sources": 0 # simplified
            }
        except Exception as e:
            return {"type": "error", "error": str(e)}
