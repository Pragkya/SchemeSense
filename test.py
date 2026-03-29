import requests
import time

BASE_URL = "http://127.0.0.1:8000/api"

def run_test():
    print("=== Testing Scheme Eligibility Copilot Backend ===")
    
    # 1. Create a dummy user profile
    # This stores the user details in the SQLite database
    print("\n1. Creating User Profile in SQLite database...")
    user_data = {
        "name": "Ramesh Kumar",
        "profile_type": "Farmer",
        "age": 45,
        "income": "Below 2 Lakhs",
        "category": "General",
        "state": "Kerala",
        "additional_details": "I am looking for coconut tree insurance."
    }
    
    try:
        response = requests.post(f"{BASE_URL}/profile", json=user_data)
        response.raise_for_status()
        user_id = response.json().get("user_id")
        print(f"✅ User created successfully! Assigned ID: {user_id}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to reach the API. Is Uvicorn running? Error: {e}")
        return

    # 2. Trigger Document Ingestion
    print("\n2. Ingesting PDFs into ChromaDB...")
    print("   (This reads the PDFs inside the knowledge_base folder. Might take a minute...)")
    try:
        ingest_resp = requests.post(f"{BASE_URL}/ingest")
        ingest_resp.raise_for_status()
        print(f"✅ Ingestion Result: {ingest_resp.json().get('message')}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Ingestion Failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(e.response.text)
        return

    # 3. Evaluate Schemes using RAG
    print(f"\n3. Running RAG Evaluation for User ID {user_id}...")
    print("   (Ollama is generating the response based on the documents. Please wait...)")
    start_time = time.time()
    
    try:
        eval_resp = requests.get(f"{BASE_URL}/evaluate_schemes/{user_id}")
        eval_resp.raise_for_status()
        eval_data = eval_resp.json()
        print(f"✅ Evaluation Completed in {time.time() - start_time:.2f} seconds!")
        
        print("\n" + "="*50)
        print("💡 RAG RECOMMENDATION RESULTS:")
        print("="*50)
        print(eval_data.get("recommendations"))
        print("\n" + "="*50)
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Evaluation failed: {e}")

if __name__ == "__main__":
    run_test()
