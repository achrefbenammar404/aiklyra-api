from src.services.third_party_services.llms.llm import LLM
from typing import  List, Dict, AsyncIterator, Any
from src.config.settings import get_settings
from src.logger.logger import get_logger
from src.utils.utils import process_model_name
import os
from azure.ai.inference.aio import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
from typing import AsyncIterator

logger = get_logger(__file__)
settings = get_settings()


class AzureNonOpenAiLLM(LLM):
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model_provider = "azure"
        self.api_version = '2024-04-01-preview'
        key = process_model_name(model_name)
        self.api_key = getattr(settings , f"API_KEY_{key}" )
        self.endpoint = getattr(settings , f"ENDPOINT_{key}")
        self.client = ChatCompletionsClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.api_key),
        )

    async def get_response(self, messages, stream=True) -> AsyncIterator[str]:
        try:

            # Prepare the message payload based on the roles (system, user, assistant)
            modified_messages = []
            for i, message in enumerate(messages):
                role = message['role']
                content = message['content']
                if role == 'user':
                    _message = message
                elif role == "system" and i == 0:
                    _message = {"role" : "system" , "content" : content}
                elif role == "system":
                    _message = {"role" : "user" , "content" : content}
                elif role == "assistant":
                    _message = message

                modified_messages.append(_message)
            response = await self.client.complete(
                stream=True,  
                messages=modified_messages  
            )

            async for update in response:
                chunk = update.choices[0].delta.content
                if chunk:
                    yield chunk

        except Exception as e:
            print(f"Error in {self.model_name} get_response: {str(e)}")
            raise