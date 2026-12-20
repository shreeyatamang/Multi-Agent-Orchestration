import os
import ssl
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("REDIS_URL")
celery = Celery("agent", broker=url, backend=url)
celery.conf.broker_use_ssl = {"ssl_cert_reqs": ssl.CERT_REQUIRED}
celery.conf.redis_backend_use_ssl = {"ssl_cert_reqs": ssl.CERT_REQUIRED}


@celery.task
def ping():
    return "pong"