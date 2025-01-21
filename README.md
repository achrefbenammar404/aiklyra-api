# **Aiklyra API**

## **Conversation Flow Analysis Application**

[![License](https://img.shields.io/badge/license-Business%20Source%20License-blue)](./LICENSE)  
[![Python Version](https://img.shields.io/badge/python-3.10-blue)](https://www.python.org/downloads/release/python-3100/)  
[![FastAPI](https://img.shields.io/badge/framework-FastAPI-green)](https://fastapi.tiangolo.com/)

---

## **1. Overview**

The **Aiklyra API** is a FastAPI-based application designed to analyze conversation data and generate insights into conversation flow. The primary goal is to help businesses understand the natural progression of conversations by clustering topics, extracting intents, and visualizing flow graphs.  

### **Key Features:**
- **Embedding and Clustering:** Leverages embeddings to group similar utterances into clusters.
- **Intent Extraction:** Generates concise labels for conversation clusters using large language models (LLMs).
- **Conversation Flow Graphs:** Visualizes topic transitions with directed graphs.
- **Pluggable LLM Support:** Seamlessly integrates with OpenAI, Azure, Google, and Groq APIs.
- **API Key Management:** Implements a robust API key system with usage tracking and credit deduction.

### **Target Audience:**
- Data scientists and analysts working in customer support.
- Developers integrating LLM-powered analytics into business applications.
- Organizations seeking actionable insights from conversation data.

---

## **2. Getting Started**

### **Prerequisites**
- **Python 3.10+**
- **Docker** (for containerized deployment)
- **MongoDB** (as the backend database)
- API credentials for LLM services (e.g., Azure OpenAI, OpenAI).

### **Installation**

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/yourusername/aiklyra-api.git
   cd aiklyra-api
   ```

2. **Set Up a Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   venv\Scripts\activate     # On Windows
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   - Create a `.env` file with necessary credentials (e.g., API keys, database URL). Refer to the example in [`.env`](./.env).

---

## **3. Usage Instructions**

### **Running Locally**

1. **Start the Server**:
   ```bash
   uvicorn app.app:app --host 0.0.0.0 --port 8000
   ```
2. **Access the API Documentation**:
   Open [http://localhost:8000/docs](http://localhost:8000/docs) to explore available endpoints using the Swagger UI.

### **Docker Deployment**

1. **Build and Run the Application**:
   ```bash
   docker-compose up --build
   ```
2. **Access the Application**:
   - HTTP: [http://localhost](http://localhost)
   - HTTPS: [https://localhost](https://localhost)

---

## **4. Repository Structure**

```plaintext
├── app/
│   ├── app.py                         # Entry point for the FastAPI app
│   ├── src/                           # Core application logic
│   │   ├── routers/                   # API route definitions
│   │   ├── services/                  # Business logic and integrations
│   │   ├── schemas/                   # Request and response models
│   │   ├── config/                    # Configuration settings
│   │   ├── logger/                    # Logging utilities
│   │   └── utils/                     # Helper functions
├── test/                              # Test files
├── documentation/                     # Additional documentation
├── Dockerfile                         # Dockerfile for FastAPI service
├── nginx.conf                         # NGINX reverse proxy configuration
├── docker-compose.yml                 # Docker Compose file for deployment
├── requirements.txt                   # Python dependencies
└── README.md                          # Project documentation
```

---

## **5. API Endpoints**

### **Root**
- **GET `/`**: Returns an ASCII art banner confirming the server is running.

### **Conversation Flow Analysis**
- **POST `/conversation-flow-analysis/base_analyse-conversation-flow`**:
  - **Description**: Analyzes conversation data to generate clusters and a flow graph.
  - **Request Body**:
    ```json
    {
      "conversation_data": {
        "conversation_1": [
          {"role": "user", "content": "Hi, I need help with my internet."},
          {"role": "assistant", "content": "Sure, what's the issue?"}
        ]
      },
      "min_clusters": 5,
      "max_clusters": 10,
      "top_k_nearest_to_centroid": 10
    }
    ```
  - **Response**:
    ```json
    {
      "transition_matrix": [[0, 1], [1, 0]],
      "intent_by_cluster": {0: "Introduction", 1: "Issue Resolution"}
    }
    ```

---

## **6. Advanced Configuration**

### **Environment Variables**
Add the following keys to your `.env` file:
```plaintext
AZURE_OPENAI_ENDPOINT=<your_endpoint>
AZURE_OPENAI_API_KEY=<your_api_key>
MONGODB_CONNECTION_STRING=<your_mongodb_uri>
EMBEDDING_MODEL_NAME=text-embedding-ada-002
LABELING_MODEL_NAME=gpt-4o
```

### **Firewall Configuration**
To ensure seamless communication between containers:
1. **Disable UFW** (not recommended for production):
   ```bash
   sudo ufw disable
   ```
2. **Adjust UFW to Allow Docker Traffic**:
   ```bash
   sudo nano /etc/default/ufw
   # Set DEFAULT_FORWARD_POLICY="ACCEPT"
   sudo ufw allow in on docker0
   sudo ufw reload
   ```

---

## **7. Testing**

### **Run Unit Tests**
```bash
pytest
```

### **Verify MongoDB Connection**
Use the script in `app/test/database/test_connection.py` to ensure the database connection is operational.

---

## **8. Contributing**

We welcome contributions! Please follow these steps:
1. **Fork the Repository**
2. **Create a Branch**:
   ```bash
   git checkout -b feature/new-feature
   ```
3. **Submit a Pull Request**.

Refer to the [CONTRIBUTING.md](./CONTRIBUTING.md) (if available) for detailed guidelines.

---

## **9. License**

This project is licensed under the **Business Source License**. See the [LICENSE](./LICENSE) file for details.

---

## **10. Acknowledgments**

Special thanks to:
- The **Aiklyra** team for their vision and support.
- OpenAI, Azure, and Google for providing excellent APIs.
