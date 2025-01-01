from dotenv import load_dotenv
from pymongo import MongoClient
import os

# Load environment variables from a .env file
load_dotenv()

# Retrieve the connection string from environment variables
connection_string = os.getenv("MONGODB_CONNECTION_STRING")

if not connection_string:
    print("Error: MONGODB_CONNECTION_STRING is not set in the .env file.")
    exit(1)

try:
    # Establish the connection
    client = MongoClient(connection_string)

    # Select a database for testing
    db = client.api_service  # Replace 'api_service' with your database name if different

    # Perform a simple command to verify the connection
    db.command("ping")
    print("Connection successful!")

except Exception as e:
    print(f"Error: {e}")
