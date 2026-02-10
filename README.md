# Zuneko Labs - Advanced LLM Infrastructure Challenge 🚀

This repository contains a production-grade, distributed LLM processing pipeline designed to handle high-volume traffic (100,000+ daily requests) with advanced requirements for cost optimization, observability, and scalability.

##  Architecture Overview

The system is built around the **Intelligent Request Router** pattern and uses asynchronous background workers to handle traffic spikes.



* **Gateway (FastAPI):** Exposes both synchronous (`/v1/chat/completions`) and asynchronous (`/v1/chat/async`) endpoints.
* **Intelligent Router:** Classifies incoming prompts by complexity (Simple, Moderate, Complex) to select the most cost-effective model.
* **Multi-Level Caching:**
    * **Exact Match:** Hash-based caching using Redis to eliminate redundant API calls.
    * **Semantic Similarity:** Cosine similarity vector search to reuse answers for slightly rephrased questions.
* **Worker Pool (Celery + Redis):** Handles high-throughput scaling using a producer-consumer queue pattern.
* **Observability Engine:** Generates structured JSON traces tracking latency, model selection, and USD cost per request.

##  Setting up LLM Providers (API Tokens)

The system supports **OpenAI**, **Anthropic**, and **Groq** (using open-source models like Llama 3).

By default, the router is configured to use **Groq** for all requests to allow for free, high-speed local testing.

1.  Create a `.env` file in the root directory.
2.  Add your API tokens. You only need the Groq key to run the default setup.

```ini
# Required for default testing
GROQ_API_KEY=gsk_your_groq_api_key_here
```


### Optional: Uncomment and add keys to enable Enterprise providers
#### OPENAI_API_KEY=sk-proj-your_openai_key_here
#### ANTHROPIC_API_KEY=sk-ant-your_anthropic_key_here




Note: To switch from Groq to OpenAI/Anthropic, update the self.routes dictionary inside src/router/intelligent_router.py.

## How to Run the System
You can run this system either using Docker (recommended for reviewers) or manually on your local machine.

Option A: Docker Compose (Recommended)
This is the easiest way to start the entire infrastructure (API Gateway, Celery Worker, and Redis Database) with a single command.

Ensure Docker Desktop is running.

Open your terminal in the project root and run:

```
docker-compose up --build
```
Wait until you see Application startup complete in the terminal logs.

To stop the system and free up ports, press Ctrl+C and then run:

```
docker-compose down

```
Option B: Manual Setup (Local Python Environment)
If you prefer to run the components separately for debugging:

Prerequisite: You must have Redis installed and running locally on port 6379 (e.g., via docker run -d -p 6379:6379 redis).

Terminal 1: Start the API Gateway


## Ensure your virtual environment is activated

```
uvicorn src.main:app --reload
```
Terminal 2: Start the Background Worker


## Ensure your virtual environment is activated
```
celery -A src.queue.worker.celery_app worker --loglevel=info
```
🧪 Testing the Endpoints
1. Test the Synchronous Flow (Instant) Open a new terminal and send a request directly to the router:

```
curl -X POST "http://localhost:8000/v1/chat/completions" \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "What is 2+2?"}], "model": "auto"}'

```
2. Test the Asynchronous Flow (Scalable Queue) Submit a job to the Celery worker pool:

```
curl -X POST "http://localhost:8000/v1/chat/async" \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "Write a python script for a web scraper."}]}'
The API will return a task_id. You can check the status of the background worker using:
```

```
curl "http://localhost:8000/v1/task/YOUR_TASK_ID"

```
## Observability & Cost Tracking
Every request generates a structured trace log. After running a few test requests, inspect the outputs/trace.jsonl file to view detailed metrics including:

Route taken (e.g., Simple -> Llama 3)

Cache hits (Exact vs Semantic)

Calculated cost in USD

End-to-end latency


