from locust import HttpUser, task, between
import json
import random
import time

class ConversationFlowAnalysisUser(HttpUser):
    wait_time = between(15, 30)
    
    @task
    def stress_test_conversation_analysis(self):
        # Define the headers including the Authorization token
        headers = {
            "accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": "Bearer 6b23568051455d8c6a23459e96cf3761989dd5dd36a5172eeede311e688d3b93"
        }
        
        # Generate randomized conversation data
        conversation_data = {}
        num_sessions = random.randint(50, 100)
        for i in range(1, num_sessions + 1):
            session_length = random.randint(10, 15)
            conversation = []
            for j in range(session_length):
                conversation.append({"role": "user", "content": f"User message {j + 1}"})
                conversation.append({"role": "assistant", "content": f"Assistant response {j + 1}"})
            conversation_data[f"session_{i}"] = conversation
        
        # Build the payload with additional parameters
        payload = {
            "conversation_data": conversation_data,
            "min_clusters": random.randint(2, 4),
            "max_clusters": random.randint(3, 6),
            "top_k_nearest_to_centroid": random.randint(5, 15)
        }
        
        # Send POST request to submit the analysis job
        with self.client.post(
            "/conversation-flow-analysis/analyse-conversation",
            headers=headers,
            data=json.dumps(payload),
            catch_response=True
        ) as post_response:
            if post_response.status_code != 200:
                post_response.failure(f"POST failed with status {post_response.status_code}")
                return
            
            try:
                response_json = post_response.json()
                job_id = response_json.get("job_id")
                if not job_id:
                    post_response.failure("No job_id found in response")
                    return
            except Exception as e:
                post_response.failure(f"Invalid JSON response: {e}")
                return
        
        # Optionally, wait a short period before polling for job status
        time.sleep(2)
        
        # Send GET request to poll the job status using the returned job_id
        with self.client.get(
            f"/conversation-flow-analysis/job-status/{job_id}",
            headers={"accept": "application/json"},
            catch_response=True
        ) as get_response:
            if get_response.status_code != 200:
                get_response.failure(f"GET failed with status {get_response.status_code}")
            else:
                try:
                    status_json = get_response.json()
                    # Check for expected fields; adjust validations as needed
                    if status_json.get("job_id") != job_id:
                        get_response.failure("Job ID mismatch in status response")
                    if "status" not in status_json:
                        get_response.failure("No job status in response")
                except Exception as e:
                    get_response.failure(f"Invalid JSON in GET response: {e}")
