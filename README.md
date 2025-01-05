# Aethra API
## Conversation Flow Analysis FastAPI Application

This repository contains a FastAPI application designed to analyze conversation data for insights into **conversation flow**, **topic clustering**, and **intent extraction**. The app leverages various Large Language Models (LLMs), including OpenAI’s GPT models and others hosted on Azure, Google, and Groq, to generate embeddings and extract meaningful intents from conversation data.

---

## Table of Contents
1. [Overview](#overview)  
2. [Features](#features)  
3. [Project Structure](#project-structure)  
4. [Getting Started](#getting-started)  
5. [Environment Variables & Configuration](#environment-variables--configuration)  
6. [Usage & Endpoints](#usage--endpoints)  
7. [How It Works](#how-it-works)  
8. [License](#license)

---

## Overview

The **Conversation Flow Analysis** application reads user–agent conversation transcripts (utterances), embeds them into vector representations, and groups them into clusters. It then extracts high-level intents from those clusters to build a "flow graph" representing how conversations naturally progress from one topic/intent to another.

#### Key Objectives:
- **Embedding**: Convert user and agent utterances into numerical vectors (embeddings) for further analysis.
- **Clustering**: Group similar utterances together to identify coherent topics or intents.
- **Intent Extraction**: Use an LLM to synthesize a short label or “intent” that captures each cluster's essence.
- **Flow Analysis**: Build a directed graph to represent transitions between conversation clusters.

---

## Features

1. **FastAPI Service**  
   - A fully operational FastAPI application that can be run locally or in production.
   - Provides a straightforward REST endpoint to analyze conversation data.

2. **LLM Integration**  
   - Pluggable architecture for multiple LLM providers (Azure, Google, Groq, etc.) via a `CollectionLLM` registry.  
   - Uses either OpenAI's `text-embedding-ada-002` or other configured models to generate embeddings.

3. **Dynamic Clustering**  
   - Clusters embeddings with KMeans, leveraging the silhouette score to choose the optimal number of clusters.

4. **Intent Extraction**  
   - Automatically generates an “intent label” for each cluster using a selected LLM.  
   - Replaces real names or sensitive data with categories (e.g., “Customer Name”).

5. **Conversation Flow Graph**  
   - Builds a transition matrix of how conversations move from one cluster to another.  
   - Creates a directed graph, prunes cycles and weak edges, and reconnects subgraphs.

6. **Configurable Environment**  
   - Loads environment-specific settings (`local`, `dev`, `prod`) from `.env` files.  
   - Flexible integration with various third-party services (e.g., Azure, Google Generative AI, Groq).

---

## Project Structure

```
app
│   app.py                        # FastAPI app entry point
│   __init__.py
│
├── src
│   ├── config
│   │   ├── settings.py           # Pydantic-based settings & env loading
│   │   └── __init__.py
│   ├── logger
│   │   ├── logger.py             # Custom colorized logger and logging decorators
│   │   └── __init__.py
│   ├── routers
│   │   ├── router_conversation_flow_analysis.py # Router for the conversation-flow endpoint
│   │   └── __init__.py
│   ├── schemas
│   │   ├── schema_conversation_flow_analysis.py # Pydantic models for request bodies
│   │   └── __init__.py
│   ├── services
│   │   ├── graph_builder
│   │   │   ├── conversations.py  # Conversation & Utterance classes
│   │   │   ├── convset_handler.py# Main logic for embedding & clustering
│   │   │   ├── embedding.py      # Embedding utility with openai API
│   │   │   ├── graph_builder.py  # Constructs transition graph from clusters
│   │   │   └── __init__.py
│   │   ├── main_services
│   │   │   └── service_conversation_flow_analysis.py # Endpoint logic orchestrating the process
│   │   └── third_party_services
│   │       └── llms
│   │           ├── azure_non_openai_llm.py
│   │           ├── azure_openai_llm.py
│   │           ├── google_llm.py
│   │           ├── groq_llms.py
│   │           ├── llm.py
│   │           ├── llm_collection.py
│   │           └── __init__.py
│   ├── utils
│   │   ├── utils.py              # Additional utility functions
│   │   └── __init__.py
│   └── __init__.py
└── __pycache__                   # Compiled Python bytecode (ignored in Git)
```

---

## Getting Started

### Prerequisites
- **Python 3.9+** (recommended)
- **pip** or **conda** to manage Python dependencies
- [**virtualenv**](https://docs.python.org/3/library/venv.html) (recommended) or any other environment manager

### Installation

1. **Clone the repository**  
   ```bash
   git clone https://github.com/yourusername/conversation-flow-analysis.git
   cd conversation-flow-analysis
   ```

2. **Create and activate a virtual environment**  
   ```bash
   python -m venv venv
   source venv/bin/activate     # On macOS/Linux
   venv\Scripts\activate        # On Windows
   ```

3. **Install dependencies**  
   ```bash
   pip install -r requirements.txt
   ```

   > If a `requirements.txt` doesn’t exist, install FastAPI, Uvicorn, scikit-learn, openai, etc. as needed.

4. **Configure environment variables** in a `.env` file (see next section).

---

## Environment Variables & Configuration

This application relies on environment variables for API keys and model settings.  
You should have a `.env` file (for **local** environment) with content like:

```bash
ENVIRONMENT=local

# Azure GPT-4
BASE_URL_GPT_FOUR="https://YOUR-AZURE-OPENAI-ENDPOINT"
API_KEY_GPT_FOUR="YOUR_AZURE_OPENAI_API_KEY"
API_VERSION_GPT_FOUR="YOUR_API_VERSION"

# Azure GPT-4o
BASE_URL_GPT_FOURO="https://YOUR-AZURE-OPENAI-ENDPOINT"
API_KEY_GPT_FOURO="YOUR_AZURE_OPENAI_API_KEY"
API_VERSION_GPT_FOURO="YOUR_API_VERSION"

# GPT-3.5 Turbo Instruct
BASE_URL_GPT_THREEFIVE_TURBO_INSTRUCT="..."
API_KEY_GPT_THREEFIVE_TURBO_INSTRUCT="..."
API_VERSION_GPT_THREEFIVE_TURBO_INSTRUCT="..."

# LLAMA 3-70B Instruct
ENDPOINT_LLAMA_THREE_SEVENZEROB_INSTRUCT="..."
API_KEY_LLAMA_THREE_SEVENZEROB_INSTRUCT="..."

# Mistral Nemo
ENDPOINT_MISTRAL_NEMO="..."
API_KEY_MISTRAL_NEMO="..."

# Phi 3.5 Mini Instruct
ENDPOINT_PHI_THREEFIVE_MINI_INSTRUCT="..."
API_KEY_PHI_THREEFIVE_MINI_INSTRUCT="..."

# GROQ
GROQ_API_KEY="..."

# Google
GOOGLE_API_KEY="..."

# OpenAI Embedding
OPENAI_API_KEY="..."

# MongoDB
MONGODB_CONNECTION_STRING="..."
```

- The `ENVIRONMENT` variable can be set to `local`, `dev`, or `prod`.  
- Adjust any other environment-specific keys as required by your deployment.

---

## Usage & Endpoints

Once the application is running, you can access:

1. **Root Endpoint**:  
   **GET** `http://localhost:8002/`  
   - Returns ASCII art to confirm the server is running.

2. **Conversation Flow Analysis Endpoint**:  
   **POST** `http://localhost:8002/conversation-flow-analysis/analyse-conversation-flow`  
   - Expects a JSON body adhering to the `ConversationFlowAnalysisRequest` schema.  

### Example Request Body

```json
{
  "conversation_data": {
    "conversation_1": [
      { "role": "user", "content": "Hi, I'm having trouble with my internet." },
      { "role": "assistant", "content": "I can help you with that. What's the issue?" },
      { "role": "user", "content": "It's running very slowly and keeps disconnecting." }
    ],
    "conversation_2": [
      { "role": "user", "content": "Hello, I'd like to upgrade my plan." },
      { "role": "assistant", "content": "Sure, I can assist with that. Which plan do you currently have?" }
    ]
  },
  "min_clusters": 5,
  "max_clusters": 10,
  "embedding_model": "text-embedding-ada-002",
  "top_k_nearest_to_centroid": 10,
  "tau": 0.1
}
```

### Example Curl Command

```bash
curl -X POST "http://localhost:8002/conversation-flow-analysis/analyse-conversation-flow" \
     -H "Content-Type: application/json" \
     -d '{
       "conversation_data": {
         "conversation_1": [
           {"role": "user", "content": "Hi, I'm having trouble with my internet."},
           {"role": "assistant", "content": "I can help you with that. What's the issue?"},
           {"role": "user", "content": "It's running very slowly and keeps disconnecting."}
         ]
       },
       "min_clusters": 5,
       "max_clusters": 10,
       "embedding_model": "text-embedding-ada-002",
       "top_k_nearest_to_centroid": 10,
       "tau": 0.1
     }'
```

A successful request returns a JSON with:
- **`transition_matrix`**: A 2D list representing the transition probabilities between clusters.  
- **`intent_by_cluster`**: A mapping of cluster IDs to short string descriptions (intents).

---

## How It Works

1. **Load Conversation Data**  
   - The request body includes `conversation_data`, a mapping of conversation IDs to lists of utterances.

2. **Embeddings Generation**  
   - Uses OpenAI or other selected LLM (e.g., `text-embedding-ada-002`) to create embeddings for each utterance.

3. **Clustering**  
   - Clusters these embeddings via KMeans, searching from `min_clusters` to `max_clusters`.
   - Chooses the best cluster count using the silhouette score.

4. **Intent Extraction**  
   - For each cluster, picks the top-K utterances closest to the cluster centroid.
   - Calls an LLM (e.g., Azure GPT-4, GPT-4o) to generate a summarized “intent” for the cluster.

5. **Conversation Flow Graph**  
   - Builds a transition matrix based on how utterances in a conversation progress cluster by cluster.
   - Generates a directed graph, removes cycles’ weakest edges, and reconnects any subgraphs.

---

## License Aethra Proprietary License

All rights to this software are owned by Aethra. Unauthorized copying of this software, via any medium, is strictly prohibited. Any distribution, modification, or usage (including commercial use) by parties outside Aethra is expressly disallowed unless a formal written license is granted by Aethra. This software is confidential and proprietary.

For inquiries about usage or licensing, please contact Aethra directly.
