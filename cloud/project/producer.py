# project/producer.py
import json
import pika
from faker import Faker
from project.db import init_db
from project.models import Contact
from project.settings import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS, QUEUE_EMAIL, QUEUE_SMS

fake = Faker()

def get_connection():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    params = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
    return pika.BlockingConnection(params)

def produce(n=10):
    init_db()
    conn = get_connection()
    ch = conn.channel()
    ch.queue_declare(queue=QUEUE_EMAIL, durable=True)
    ch.queue_declare(queue=QUEUE_SMS, durable=True)

    for _ in range(n):
        fullname = fake.name()
        email = fake.email()
        phone = fake.msisdn()[:10]
        preferred = fake.random_element(elements=("email","sms"))
        contact = Contact(fullname=fullname, email=email, phone=phone, preferred=preferred)
        contact.save()
        payload = {"contact_id": str(contact.id)}
        # choose queue based on preferred
        queue = QUEUE_EMAIL if contact.preferred=="email" else QUEUE_SMS
        ch.basic_publish(
            exchange="",
            routing_key=queue,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                delivery_mode=2,  # persistent
            )
        )
        print(f"[x] Put contact {contact.id} to {queue}")
    conn.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-n","--number", type=int, default=10, help="number of contacts")
    args = parser.parse_args()
    produce(args.number)
