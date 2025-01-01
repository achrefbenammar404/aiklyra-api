from src.services.conversational_agent.llms.llm import LLM
from typing import List, AsyncIterator, Any, Union , Dict 
import google.generativeai as genai
from src.config.settings import get_settings
from src.logger.logger import get_logger
from typing import AsyncIterator


logger = get_logger(__file__)
settings = get_settings()

class GoogleLLM(LLM):
    def __init__(self, model_name: str):
        super().__init__(model_name, "Google")
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.client = genai.GenerativeModel(model_name=self.model_name)

    async def get_response(
        self,
        messages: List[Dict[str , str]], 
        stream: bool = False, 
        max_tokens: int = None
    ) -> Union[str, AsyncIterator[str]]:
        try:
            modified_messages = []
            for message in messages:
                role = message['role']
                if role == 'assistant':
                    role = 'model'
                elif role == 'system':
                    role = 'user'
                modified_message = {
                    'role': role,
                    'parts': message['content']
                }
                modified_messages.append(modified_message)

            if len(modified_messages) > 0:
                chat = self.client.start_chat(history=modified_messages[:-1])
                response = await chat.send_message_async(modified_messages[-1], stream=stream)
            else:
                chat = self.client.start_chat(history=[])
                response = await chat.send_message_async(modified_messages[0], stream=stream)

            if stream:
                async for chunk in response:
                    yield chunk.text
            else:
                yield response.text

        except Exception as e:
            print(f"Error in {self.model_name} get_response: {str(e)}")
            raise

