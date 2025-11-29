# project/consumer_sms.py
import json, time
import pika
from project.db import init_db
from project.models import Contact
from project.settings import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS, QUEUE_SMS

def send_sms(contact: Contact):
    print(f"[send_sms] Sending SMS to {contact.phone} for {contact.fullname}")
    time.sleep(1)
    return True

def main():
    init_db()
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    params = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials)
    conn = pika.BlockingConnection(params)
    ch = conn.channel()
    ch.queue_declare(queue=QUEUE_SMS, durable=True)

    def callback(ch, method, properties, body):
        data = json.loads(body)
        cid = data.get("contact_id")
        print("[>] Received", cid)
        contact = Contact.objects(id=cid).first()
        if not contact:
            print("Contact not found:", cid)
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return
        success = send_sms(contact)
        if success:
            contact.update(set__sent=True)
            print(f"[v] Marked sent: {cid}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    ch.basic_qos(prefetch_count=1)
    ch.basic_consume(queue=QUEUE_SMS, on_message_callback=callback)
    print("[*] Waiting for messages in SMS queue. To exit press CTRL+C")
    ch.start_consuming()

if __name__ == "__main__":
    main()
