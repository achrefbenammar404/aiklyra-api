from src.services.conversational_agent.llms.llm import LLM
from typing import Union, List, Dict, AsyncIterator, Any
from src.config.settings import get_settings
from src.logger.logger import get_logger
from typing import AsyncIterator
from groq import AsyncGroq

logger = get_logger(__file__)
settings = get_settings()

class GroqLLM(LLM) : 
    def __init__(self , model_name : str):
        """ 
        Args:
            model_name (str): The name of the model.
            model_provider (str): The provider or company behind the model
        """      
        self.model_name = model_name
        self.model_provider = "Groq"
        self.client = AsyncGroq(api_key = settings.GROQ_API_KEY)
    
    async def get_response(
            self , 
            messages : List[Dict[str , str]] , 
            stream : bool = True,
            max_tokens : int = None 
    ) -> Union[str , AsyncIterator[str]] : 
        try : 
            response = await self.client.chat.completions.create(
                messages = messages , 
                model = self.model_name ,
                stream = stream, 
                max_tokens=max_tokens
            )
            if stream:
                async for token in response:
                    if token and len(token.choices) and token.choices[0].delta.content:
                        yield token.choices[0].delta.content
                    yield ""
            else:
                yield response.choices[0].message.content
        except Exception as e : 
            logger.error(f"Error in {self.model_name} get_response : {e}")
            raise 
