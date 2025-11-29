# project/consumer_email.py
import json
import time
import pika
from project.db import init_db
from project.models import Contact
from project.settings import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS, QUEUE_EMAIL
# stub for sending email
def send_email(contact: Contact):
    print(f"[send_email] Sending email to {contact.email} for {contact.fullname}")
    time.sleep(1)  # simulate delay
    return True

def main():
    init_db()
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    params = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
    conn = pika.BlockingConnection(params)
    ch = conn.channel()
    ch.queue_declare(queue=QUEUE_EMAIL, durable=True)

    def callback(ch, method, properties, body):
        data = json.loads(body)
        cid = data.get("contact_id")
        print("[>] Received", cid)
        contact = Contact.objects(id=cid).first()
        if not contact:
            print("Contact not found:", cid)
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return
        success = send_email(contact)
        if success:
            contact.update(set__sent=True)
            print(f"[v] Marked sent: {cid}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    ch.basic_qos(prefetch_count=1)
    ch.basic_consume(queue=QUEUE_EMAIL, on_message_callback=callback)
    print("[*] Waiting for messages in EMAIL queue. To exit press CTRL+C")
    ch.start_consuming()

if __name__ == "__main__":
    main()
