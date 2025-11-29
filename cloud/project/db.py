# project/db.py
from mongoengine import connect
from project.settings import MONGO_URI

def init_db():
    connect(host=MONGO_URI)
