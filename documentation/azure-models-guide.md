# Using the Azure OpenAI API: A Step-by-Step Guide

This document provides an example of how to use the Azure OpenAI API to interact with the GPT-4o-mini model for chat completions. 

## Prerequisites
To use the Azure OpenAI API, you need the following:
- Azure OpenAI resource endpoint
- API key for authentication
- Azure OpenAI deployment name and API version

## Python Example: Chat Completion

The following Python code demonstrates how to interact with the Azure OpenAI API to create a chat-based completion.

### Import the Azure OpenAI Client
```python
from azure.ai.openai import AzureOpenAI
```

### Set Up the Client
Initialize the Azure OpenAI client with the necessary configurations:

```python
client = AzureOpenAI(
    azure_endpoint="<YOUR_AZURE_ENDPOINT>",  # Replace with your Azure endpoint
    api_key="<YOUR_API_KEY>",               # Replace with your API key
    api_version="2024-08-01-preview",       # Specify the API version
    azure_deployment="gpt-4o-mini"          # Specify your deployment name
)
```

### Create a Chat Completion
Send a request to the chat completions endpoint with a structured conversation:

```python
chat_completion = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What's the weather like today?"},
        {"role": "assistant", "content": "Could you please specify your location?"},
        {"role": "user", "content": "I'm in New York City."}
    ]
)
```

### Handle the Response
The `chat_completion` object contains the model's response. You can print or process it as needed:

```python
print(chat_completion)
```

## Example Output
The output will include the model's reply and metadata about the request. For instance:

```json
{
    "id": "chatcmpl-xxxxxxxxxxxxx",
    "object": "chat.completion",
    "created": 1677611133,
    "model": "gpt-4o-mini",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "Today's weather in New York City is sunny with a high of 75°F."
            },
            "finish_reason": "stop"
        }
    ]
}
```

## Notes
- Replace `<YOUR_AZURE_ENDPOINT>` and `<YOUR_API_KEY>` with your actual Azure OpenAI endpoint and API key.
- Customize the `messages` array to reflect the conversation you want to simulate.
- For more details on the Azure OpenAI API, refer to the [official documentation](https://learn.microsoft.com/en-us/azure/cognitive-services/openai/).

This example provides a basic overview of interacting with the Azure OpenAI service. Expand on this code to integrate it into your specific application.
