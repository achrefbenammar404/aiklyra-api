from src.services.third_party_services.llms.llm import LLM
from typing import Union, List, Dict, AsyncIterator, Any
from src.services.third_party_services.llms import azure_non_openai_llm , azure_openai_llm , groq_llms, google_llm
from src.config.settings import get_settings
from src.logger.logger import get_logger




logger = get_logger(__file__)
settings = get_settings()


class CollectionLLM : 
    llm_collection : Dict[str , LLM ] = {
        #-------AZURE-HOSTED--------#
        "gpt-4" : azure_openai_llm.AzureOpenAILLM("gpt-4"),
        "gpt-4o" : azure_openai_llm.AzureOpenAILLM("gpt-4o"),
        "llama-3-70b-instruct" : azure_non_openai_llm.AzureNonOpenAiLLM("llama-3-70b-instruct"),
        "mistral-nemo" : azure_non_openai_llm.AzureNonOpenAiLLM("mistral-nemo"),
        "phi-3.5-mini-instruct" : azure_non_openai_llm.AzureNonOpenAiLLM("phi-3.5-mini-instruct"),
        #-------Google-HOSTED-------#
        "gemini-1.5-flash": google_llm.GoogleLLM(model_name="gemini-1.5-flash"),
        #-------GROQ-HOSTED----------#
        "llama-3.2-90b-text-preview" : groq_llms.GroqLLM("llama-3.2-90b-text-preview") ,
        "llama-3.2-1b-preview" : groq_llms.GroqLLM("llama-3.2-1b-preview") ,
        "gemma-7b-it" : groq_llms.GroqLLM("gemma-7b-it") ,
        "llama-3.2-3b-preview" : groq_llms.GroqLLM("llama-3.2-3b-preview") ,
        "llama-3.1-8b-instant" : groq_llms.GroqLLM("llama-3.1-8b-instant") ,
        "llama3-groq-8b-8192-tool-use-preview" : groq_llms.GroqLLM("llama3-groq-8b-8192-tool-use-preview") ,
        "gemma2-9b-it" : groq_llms.GroqLLM("gemma2-9b-it") ,
        "llama3-70b-8192" : groq_llms.GroqLLM("llama3-70b-8192") ,
        "llama-3.2-11b-text-preview" : groq_llms.GroqLLM("llama-3.2-11b-text-preview") ,
        "llama-3.1-70b-versatile" : groq_llms.GroqLLM("llama-3.1-70b-versatile") ,
        "llama-guard-3-8b" : groq_llms.GroqLLM("llama-guard-3-8b") ,
        "mixtral-8x7b-32768" : groq_llms.GroqLLM("mixtral-8x7b-32768") ,
    }


