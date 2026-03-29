# Scheme Eligibility Copilot Backend

## Overview
This backend powers a Scheme Eligibility Copilot, designed to help Indian citizens and MSMEs discover and understand government schemes. It uses **FastAPI**, **SQLite**, and a **Retrieval-Augmented Generation (RAG)** pipeline powered by **LangChain**, **ChromaDB**, and a local **Ollama** model (`llama3.1:3b`). 

## Prerequisites
- **Python 3.9+**
- **Ollama**: Ensure Ollama is installed locally.
- **llama3.1:3b**: Ensure the model is downloaded and running in Ollama (`ollama pull llama3.1:3b`).

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Prepare Knowledge Base**
   - Ensure you place your Scheme PDF documents in the `knowledge_base` folder within this directory.
   - Example PDFs: `Ayushman Bharat.pdf`, `Coconut Palm Insurance Scheme.pdf`, etc.

3. **Start the Development Server**
   ```bash
   uvicorn main:app --reload
   ```

## API Testing (via Swagger)
Once the server is running, navigate to:
[http://localhost:8000/docs](http://localhost:8000/docs)

### Core Workflow:

1. **User Profile Creation (`POST /api/profile`)**
   - Provide user details (name, age, state, profile_type, etc.).
   - This returns a `user_id` stored in SQLite.
   
2. **Ingest PDFs (`POST /api/ingest`)**
   - Triggers the digestion of PDFs from the `knowledge_base/` into Chroma (`vectordb/`).
   
3. **Evaluate Eligibility (`GET /api/evaluate_schemes/{user_id}`)**
   - Provide the generated `user_id`. The backend will use LLM inference (llama3.1:3b) to evaluate which PDF schemes the user qualifies for along with benefits and required documents.

4. **Conversational Follow-up (`POST /api/chat`)**
   - Allows users to ask questions like: "What is the premium for the coconut palm scheme?"
