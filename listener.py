import pika
import requests
import json
import logging
import os

# Config from environment
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
QUEUE_NAME = os.getenv('RABBITMQ_QUEUE', 'my_queue')
API_ENDPOINT = os.getenv('API_ENDPOINT', 'http://host.docker.internal/api/event-dispatch')

# Logger setup
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s - %(message)s')

def callback(ch, method, properties, body):
    try:
        logging.info(f"Received: {body.decode()}")
        data = json.loads(body.decode())

        response = requests.post(API_ENDPOINT, json=data, timeout=5)

        if response.status_code == 200:
            logging.info("✔ Message acknowledged and dispatched.")
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            logging.warning(f"❌ Failed: HTTP {response.status_code} - {response.text}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    except Exception as e:
        logging.exception("❌ Exception during message processing.")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)

    logging.info(f"🟢 Listening on queue: {QUEUE_NAME}")
    channel.start_consuming()

if __name__ == '__main__':
    main()

