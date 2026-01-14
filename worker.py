import json
from dataclasses import asdict
from typing import *
import pika
from notifications.util import EmailNotification, get_default_email_notification
from notifications.NotifierEmail import send
import os

from dotenv import load_dotenv
load_dotenv()

import logging
logger = logging.getLogger(__name__)

amqp_host = os.getenv("AMQP_HOST")
logger.debug(f"AMQP_HOST {amqp_host}")
amqp_port = os.getenv("AMQP_PORT")
logger.debug(f"AMQP_PORT {amqp_port}")
amqp_port = int(amqp_port)

class Worker:
    def __init__(self, channel, queue_name: str, closure: Callable[[Dict], Any]):
        self.ch = channel
        self.queue_name = queue_name
        self.queue = channel.queue_declare(queue=self.queue_name)
        channel.basic_qos(prefetch_count=1)
        self.callback = closure

    def start(self):
        self.ch.basic_consume(
            queue=self.queue_name,
            on_message_callback=self.handle_message
        )
        logger.info(f"Worker waiting for messages on {self.queue_name}")
        self.ch.start_consuming()

    def handle_message(self, ch, method, properties, body):
        logger.info(f"Received message on queue {self.queue_name}")
        body_string = body.decode()
        data_json = json.loads(body_string)
        logger.info(data_json)
        logger.info(f"Calling callback")
        self.callback(data_json)
        ch.basic_ack(delivery_tag=method.delivery_tag)

def test_worker():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost', port=5672)
    )
    channel = connection.channel()

    def wrapped_send(msg: Dict) -> None:
        notif = EmailNotification(**msg)
        send(notif)
    worker = Worker(channel, 'notifications', wrapped_send)

    msg = get_default_email_notification()
    channel.basic_publish(
        exchange='',
        routing_key='notifications',
        body=(json.dumps(asdict(msg)).encode()),
    )

    worker.start()
    connection.close()

def run_worker():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=amqp_host, port=amqp_port)
    )
    channel = connection.channel()

    def wrapped_send(msg: Dict) -> None:

        notif = EmailNotification(**msg)
        send(notif)
    worker = Worker(channel, 'notifications', wrapped_send)

    worker.start()

if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    run_worker()