import json
from dataclasses import asdict
from typing import *
import pika
from notifications.util import EmailNotification, get_default_email_notification
from notifications.NotifierEmail import send
import os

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
        print(f"Worker listening on {self.queue_name}...")
        self.ch.start_consuming()

    def handle_message(self, ch, method, properties, body):
        body_string = body.decode()
        data_json = json.loads(body_string)
        print(data_json)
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
        pika.ConnectionParameters(host=aqmp_host, port=aqmp_port)
    )
    channel = connection.channel()

    def wrapped_send(msg: Dict) -> None:

        notif = EmailNotification(**msg)
        send(notif)
    worker = Worker(channel, 'notifications', wrapped_send)

    worker.start()

if __name__ == '__main__':
    from dotenv import load_dotenv

    load_dotenv()
    aqmp_host = os.getenv("AQMP_HOST")
    aqmp_port = int(os.getenv("AQMP_PORT"))

    run_worker()