import json
from typing import *
import pika
from notifications.util import EmailNotification
from notifications.NotifierEmail import send

class Worker():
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

def main():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost', port=5672)
    )
    channel = connection.channel()

    worker = Worker(channel, 'hello', print)


    channel.basic_publish(
        exchange='',
        routing_key='hello',
        body=(json.dumps({'hi': 'Hello World!'}).encode()),
    )

    worker.start()

    connection.close()

if __name__ == '__main__':
    main()