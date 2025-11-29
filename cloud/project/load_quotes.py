# project/load_quotes.py
import os, json
from project.db import init_db
from project.models import Author, Quote

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
QUOTES_JSON = os.path.join(BASE_DIR, "qoutes.json")

def load_quotes(drop_existing=False):
    init_db()
    if drop_existing:
        Quote.drop_collection()

    if not os.path.exists(QUOTES_JSON):
        print("qoutes.json not found")
        return

    with open(QUOTES_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    inserted = 0
    skipped = 0
    for item in data:
        author_name = item.get("author")
        if not author_name:
            skipped += 1
            continue
        author = Author.objects(fullname__iexact=author_name).first()
        if not author:
            # create minimal author
            author = Author(fullname=author_name).save()
            print(f"Created missing author: {author_name}")

        q = Quote(
            tags=item.get("tags", []),
            author=author,
            quote=item.get("quote", "")
        )
        q.save()
        inserted += 1
    print(f"Quotes loaded. Inserted: {inserted}, Skipped: {skipped}")

if __name__ == "__main__":
    load_quotes(drop_existing=False)
