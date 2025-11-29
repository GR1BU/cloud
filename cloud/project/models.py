# project/models.py
from mongoengine import (
    Document, StringField, ListField, ReferenceField, DateTimeField, BooleanField, EmailField
)
from datetime import datetime

class Author(Document):
    meta = {"collection": "authors"}
    fullname = StringField(required=True, unique=True)
    born_date = StringField()
    born_location = StringField()
    description = StringField()
    created_at = DateTimeField(default=datetime.utcnow)

class Quote(Document):
    meta = {"collection": "quotes"}
    tags = ListField(StringField())
    author = ReferenceField(Author, required=True)
    quote = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)

class Contact(Document):
    meta = {"collection": "contacts"}
    fullname = StringField(required=True)
    email = EmailField(required=True)
    phone = StringField()  # optional phone
    preferred = StringField(choices=("email","sms"), default="email")
    sent = BooleanField(default=False)   # indicates if message sent
    created_at = DateTimeField(default=datetime.utcnow)
