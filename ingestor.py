import os
from email.message import EmailMessage
import json
from dataclasses import asdict
from fastapi import FastAPI, Query
import pika
from typing import *
from notifications.util import get_default_email_notification
from dotenv import load_dotenv

load_dotenv()
aqmp_host = os.getenv("AQMP_HOST")
aqmp_port = int(os.getenv("AQMP_PORT"))

app = FastAPI()

def test_batch_emails(n):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=aqmp_host, port=aqmp_port)
    )
    channel = connection.channel()

    for i in range(n):
        msg = get_default_email_notification()
        channel.basic_publish(
            exchange='',
            routing_key='notifications',
            body=(json.dumps(asdict(msg)).encode()),
        )
        print(msg)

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
    import uvicorn
    uvicorn.run("ingestor:app", host='0.0.0.0', port=8000, reload=False)