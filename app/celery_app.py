import os
import ssl
from celery import Celery
from dotenv import load_dotenv
from langgraph.types import Command

load_dotenv()

url = os.getenv("REDIS_URL")
celery = Celery("agent", broker=url, backend=url)
celery.conf.broker_use_ssl = {"ssl_cert_reqs": ssl.CERT_REQUIRED}
celery.conf.redis_backend_use_ssl = {"ssl_cert_reqs": ssl.CERT_REQUIRED}


def _summary(result):
    if "__interrupt__" in result:
        return {"status": "waiting", "report": result["__interrupt__"][0].value["report"]}
    return {"status": "done", "report": result["messages"][-1].content}


@celery.task
def start_task(thread_id, task):
    from app.supervisor import graph
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}
    return _summary(graph.invoke({"messages": [("user", task)]}, config))


@celery.task
def resume_task(thread_id, answer):
    from app.supervisor import graph
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}
    return _summary(graph.invoke(Command(resume=answer), config))