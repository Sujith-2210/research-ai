import logging
import json
from google import genai
from google.genai import types
from src.utils.config import Config
from src.agents.knowledge_manager import KnowledgeManager

logger = logging.getLogger(__name__)

class QuizGenerator:
    def __init__(self, client: genai.Client, knowledge_manager: KnowledgeManager):
        self.client = client
        self.knowledge_manager = knowledge_manager
        self.model = Config.MODEL_NAME

    def calculate_next_review(self, quality: int, repetitions: int, ease_factor: float, interval: int):
        """
        Calculates the next review interval using the SM-2 algorithm.
        quality: 0-5 (5 is best)
        """
        if quality >= 3:
            if repetitions == 0:
                interval = 1
            elif repetitions == 1:
                interval = 6
            else:
                interval = int(interval * ease_factor)
            
            repetitions += 1
            ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        else:
            repetitions = 0
            interval = 1
        
        if ease_factor < 1.3:
            ease_factor = 1.3
            
        return repetitions, ease_factor, interval

    async def update_performance(self, topic: str, score: int, total: int):
        """
        Updates the performance metrics for a topic.
        score: Number of correct answers
        total: Total questions
        """
        quality = int((score / total) * 5) # Map percentage to 0-5 scale
        
        # In a real app, we would fetch previous state from DB
        # For now, we assume defaults or stateless update
        repetitions = 0
        ease_factor = 2.5
        interval = 0
        
        new_reps, new_ef, new_interval = self.calculate_next_review(quality, repetitions, ease_factor, interval)
        
        import datetime
        next_review_date = datetime.datetime.now() + datetime.timedelta(days=new_interval)
        
        logger.info(f"Performance updated for {topic}: Quality={quality}, Next Review={next_review_date.date()}")
        
        # Store this update in Memory Bank (as a performance record)
        content = f"Quiz Performance: {topic}\nScore: {score}/{total}\nNext Review: {next_review_date.date()}"
        metadata = {
            "topic": topic,
            "type": "performance_record",
            "next_review": str(next_review_date.date())
        }
        await self.knowledge_manager.memory_service.store_knowledge(content, metadata)
        
        return {
            "quality": quality,
            "next_review_days": new_interval
        }

    async def generate_quiz(self, topic: str, num_questions: int = 5):
        """
        Generates a quiz based on the knowledge available for a topic.
        """
        logger.info(f"Generating quiz for topic: {topic}")

        # 1. Retrieve knowledge
        knowledge_items = await self.knowledge_manager.retrieve_knowledge(topic)
        
        if not knowledge_items:
            # Fallback if no knowledge found, or generate generic questions
            context = f"Topic: {topic}"
        else:
            context = "\n".join([str(item) for item in knowledge_items])

        # 2. Generate questions
        system_instruction = """
        You are a Quiz Generator. Create a quiz to test the user's understanding of the provided topic.
        Generate multiple-choice questions with 4 options and 1 correct answer.
        Provide an explanation for the correct answer.
        Format the output as a JSON object with a 'questions' list.
        """

        prompt = f"""
        Topic: {topic}
        Number of questions: {num_questions}
        
        Context:
        {context}
        
        Generate the quiz.
        """

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json"
                )
            )
            
            return json.loads(response.text)
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            return {"error": str(e)}
