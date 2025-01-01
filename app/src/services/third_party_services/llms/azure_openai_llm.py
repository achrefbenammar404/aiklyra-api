from src.services.conversational_agent.llms.llm import LLM
from typing import Union, List, Dict, AsyncIterator, Any
from openai import  AsyncAzureOpenAI
from src.config.settings import get_settings
from src.logger.logger import get_logger
from src.utils.utils import process_model_name
from typing import AsyncIterator

logger = get_logger(__file__)
settings = get_settings()

class AzureOpenAILLM(LLM):
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model_provider = "azure"
        key = process_model_name(model_name)
        self.client = AsyncAzureOpenAI(
            base_url=getattr(settings , f"BASE_URL_{key}"),
            api_key=getattr(settings , f"API_KEY_{key}"),
            api_version=getattr(settings , f"API_VERSION_{key}")
        )

    async def get_response(
        self,
        messages: List[Dict[str, Any]], 
        stream: bool = True , 
        max_tokens: int = None
    ) -> Union[str, AsyncIterator[str]]:
        try:
            response = await self.client.chat.completions.create(
                messages=messages,
                model=self.model_name,
                stream=stream,
                max_tokens=max_tokens
            )
            if stream:
                async for token in response:
                    if token and len(token.choices) and token.choices[0].delta.content:
                        yield token.choices[0].delta.content
                    yield ""
            else:
                yield response.choices[0].message.content
        except Exception as e:
            print(f"Error in {self.model_name} get_response: {str(e)}")
            raise