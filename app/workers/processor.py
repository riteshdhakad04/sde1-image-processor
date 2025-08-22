from rq import Queue
from redis import Redis
from app.config import REDIS_URL

# Create a queue named 'image_jobs'
def get_queue() -> Queue:
    conn = Redis.from_url(REDIS_URL)
    return Queue("image_jobs", connection=conn)
