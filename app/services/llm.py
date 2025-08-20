#Using groq api
from typing import AsyncGenerator
from groq import Groq
from app.core.config import settings
from app.core.logging import logger

class LLMService:
    """Service for LLM interactions with streaming support using Groq"""
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.LLM_MODEL
    
    async def generate_streaming(self, system_prompt: str, user_message: str) -> AsyncGenerator[str, None]:
        """Generate streaming response"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                stream=True,
                max_tokens=1000,
                temperature=0.2,
                top_p=1,
                stop=None
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"LLM streaming error: {e}")
            yield f"Error generating response: {str(e)}"
    
    async def generate_complete(self, system_prompt: str, user_message: str) -> str:
        """Generate complete response (non-streaming)"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=1000,
                temperature=0.2,
                top_p=1,
                stop=None
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return f"Error generating response: {str(e)}"

# Global instance
llm_service = LLMService()
