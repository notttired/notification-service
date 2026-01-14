import os
from email.message import EmailMessage
import json
from dataclasses import asdict
from fastapi import FastAPI, Query
import pika
from typing import *
from notifications.util import get_default_email_notification
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

app = FastAPI()

amqp_host = os.getenv("AMQP_HOST")
logger.debug(f"AMQP_HOST {amqp_host}")
amqp_port = os.getenv("AMQP_PORT")
logger.debug(f"AMQP_PORT {amqp_port}")
amqp_port = int(amqp_port)

def test_batch_emails(n):
    logger.info(f"Testing batch emails for {n} emails")
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=amqp_host, port=amqp_port)
    )
    channel = connection.channel()

    for i in range(n):
        msg = get_default_email_notification()
        channel.basic_publish(
            exchange='',
            routing_key='notifications',
            body=(json.dumps(asdict(msg)).encode()),
        )
        logger.info(f"Produced mesage")

@app.get("/send_email_notification")
async def send_email_notification(num: int = Query(gt=0, description="Number of emails to send")):
    if num > 10 ** 6: return {
        "status": "failure",
        "message": "Too many emails to send",
    }

    test_batch_emails(num)
    return {
        "status": "success",
        "message": f"{num} emails sent successfully",
    }


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    import uvicorn
    uvicorn.run("ingestor:app", host='0.0.0.0', port=8000, reload=False)