from locust import HttpUser, task, between
import json
import random

class ConversationFlowAnalysisUser(HttpUser):
    wait_time = between(15, 30)  
    @task
    def stress_test_conversation_analysis(self):
        headers = {
            "accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": "Bearer 6b23568051455d8c6a23459e96cf3761989dd5dd36a5172eeede311e688d3b93"
        }

        conversation_data = {}
        num_sessions = random.randint(50, 100)  

        for i in range(1, num_sessions + 1):
            session_length = random.randint(10, 15) 
            conversation = []

            for j in range(session_length):
                conversation.append({"role": "user", "content": f"User message {j + 1}"})
                conversation.append({"role": "assistant", "content": f"Assistant response {j + 1}"})

            conversation_data[f"session_{i}"] = conversation

        payload = {
            "conversation_data": conversation_data,
            "min_clusters": random.randint(2, 4),
            "max_clusters": random.randint(3, 6),
            "top_k_nearest_to_centroid": random.randint(5, 15)
        }

        self.client.post(
            "/conversation-flow-analysis/base_analyse-conversation-flow",  # Only the endpoint, not full URL
            headers=headers,
            data=json.dumps(payload)
        )
