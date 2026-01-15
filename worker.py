import json
from dataclasses import asdict
from typing import *
import pika
import asyncio
from notifications.util import EmailNotification, get_default_email_notification
from notifications.NotifierEmail import send
import os
import threading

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
    def __init__(self, channel, queue_name: str, loop: asyncio.EventLoop, closure: Callable[[Dict], Any]):
        self.ch = channel
        self.queue_name = queue_name
        self.queue = channel.queue_declare(queue=self.queue_name)
        channel.basic_qos(prefetch_count=1)
        self.loop = loop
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

        future = asyncio.run_coroutine_threadsafe(self.callback(data_json), self.loop)

        def on_async_done(fut):
            try:
                fut.result()
                self.ch.connection.add_callback_threadsafe(
                    lambda: self.ch.basic_ack(delivery_tag=method.delivery_tag)
                )
            except Exception as e:
                logger.error(f"Async send failed: {e}")
                self.ch.connection.add_callback_threadsafe(
                    lambda: self.ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
                )

        future.add_done_callback(on_async_done)

def run_worker(loop):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=amqp_host, port=amqp_port)
    )
    channel = connection.channel()

    produce_test_message(channel)

    async def wrapped_send(msg: Dict) -> None:
        notif = EmailNotification(**msg)
        await send(notif)

    worker = Worker(channel, 'notifications', loop, wrapped_send)

    worker.start()

def produce_test_message(ch):
    msg = get_default_email_notification()
    ch.basic_publish(
        exchange='',
        routing_key='notifications',
        body=(json.dumps(asdict(msg)).encode()),
    )
    logger.info(f"Produced {msg}")

if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    main_loop = asyncio.new_event_loop()

    worker_thread = threading.Thread(target=run_worker, args=(main_loop,)).start()

    main_loop.run_forever()