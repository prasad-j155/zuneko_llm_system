from celery import Celery
from ..config import settings
import asyncio

# 1. Initialize Celery
# "broker": Where to put the messages (Redis)
# "backend": Where to store the results (Redis)
celery_app = Celery(
    "zuneko_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# 2. Configuration for Production
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Resilience: If a worker crashes, don't lose the task! 
    task_acks_late=True,
)

# 3. Import the Intelligent Router
# We need to run the router logic INSIDE the worker
from ..router.intelligent_router import IntelligentRouter

# We create one router instance per worker process to save memory
router_instance = None

def get_router():
    global router_instance
    if router_instance is None:
        router_instance = IntelligentRouter()
    return router_instance

# 4. The Actual Task (The "Job")
@celery_app.task(name="process_llm_request", bind=True)
def process_llm_request(self, prompt: str):
    """
    This function runs on the Background Worker, not the Main API.
    """
    # Celery is synchronous by default, but our Router is Async.
    # We need a helper to run async code here.
    
    loop = asyncio.get_event_loop()
    if loop.is_closed():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    router = get_router()
    
    try:
        # Run the complex routing logic
        result = loop.run_until_complete(router.route_request(prompt))
        return result
    except Exception as e:
        # If it fails, retry automatically! (Resilience Requirement) 
        # Exponential Backoff: Wait 2s, then 4s, then 8s...
        raise self.retry(exc=e, countdown=2 ** self.request.retries)