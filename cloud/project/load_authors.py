# project/load_authors.py
import os, json
from project.db import init_db
from project.models import Author

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
AUTHORS_JSON = os.path.join(BASE_DIR, "authors.json")

def load_authors(drop_existing=False):
    init_db()
    if drop_existing:
        Author.drop_collection()

    if not os.path.exists(AUTHORS_JSON):
        print("authors.json not found")
        return

    with open(AUTHORS_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    inserted = 0
    for item in data:
        fullname = item.get("fullname")
        if not fullname:
            continue
        exists = Author.objects(fullname__iexact=fullname).first()
        if exists:
            # update
            exists.update(
                set__born_date=item.get("born_date",""),
                set__born_location=item.get("born_location",""),
                set__description=item.get("description",""),
            )
        else:
            a = Author(
                fullname=fullname,
                born_date=item.get("born_date",""),
                born_location=item.get("born_location",""),
                description=item.get("description",""),
            )
            a.save()
            inserted += 1
    print(f"Authors loaded. Inserted: {inserted}")

if __name__ == "__main__":
    load_authors(drop_existing=False)
