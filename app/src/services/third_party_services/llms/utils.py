import json
from typing import Dict, Union

def pre_process_llm_output(function_calling_message: str) -> Dict[str, Union[str, Dict]]:
    start_idx = function_calling_message.find('{')
    end_idx = function_calling_message.rfind('}')
    
    try:
        if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
            # Extract the JSON-like string part
            json_str = function_calling_message[start_idx:end_idx + 1]
            
            # Allow only alphanumeric characters and necessary dictionary-building characters
            allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789{}[]:,\"' ")
            processed_str = [char for char in json_str if char in allowed_chars]
            
            processed_json_str = ''.join(processed_str)
            
            # Attempt to load the processed string as JSON
            func_call = json.loads(processed_json_str)
            return func_call
    except Exception as e:
        print(f"Error: {e}")
        return function_calling_message
