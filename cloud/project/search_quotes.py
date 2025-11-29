# project/search_quotes.py
import re, os, json
from typing import List
from project.db import init_db
from project.models import Author, Quote
from project.settings import REDIS_HOST, REDIS_PORT
import redis

REDIS_TTL = 60*60  # 1 hour

def get_redis():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

def cache_get(key):
    r = get_redis()
    val = r.get(key)
    if val:
        return json.loads(val)
    return None

def cache_set(key, obj):
    r = get_redis()
    r.set(key, json.dumps(obj, ensure_ascii=False), ex=REDIS_TTL)

def quotes_to_simple(quotes):
    """Serialize quote docs to simple dicts for cache/print"""
    res = []
    for q in quotes:
        res.append({
            "quote": q.quote,
            "author": q.author.fullname,
            "tags": q.tags
        })
    return res

def search_by_name(value: str, use_cache=True) -> List[Quote]:
    k = f"name:{value.lower()}"
    if use_cache:
        cached = cache_get(k)
        if cached is not None:
            return cached

    v = value.strip()
    if " " in v and len(v) > 2:
        authors = Author.objects(fullname__iexact=v)
    else:
        authors = Author.objects(fullname__icontains=v)  # partial
    results = []
    for a in authors:
        for q in Quote.objects(author=a):
            results.append(q)
    simple = quotes_to_simple(results)
    if use_cache:
        cache_set(k, simple)
    return simple

def search_by_tag(value: str, use_cache=True) -> List[Quote]:
    k = f"tag:{value.lower()}"
    if use_cache:
        cached = cache_get(k)
        if cached is not None:
            return cached

    # exact first
    exact = Quote.objects(tags__iexact=value)
    if exact.count() > 0:
        results = list(exact)
    else:
        results = list(Quote.objects(tags__icontains=value))
    simple = quotes_to_simple(results)
    if use_cache:
        cache_set(k, simple)
    return simple

def search_by_tags_list(value: str, use_cache=True) -> List[Quote]:
    parts = [p.strip() for p in value.split(",") if p.strip()]
    if not parts:
        return []
    k = f"tags:{','.join(parts).lower()}"
    if use_cache:
        cached = cache_get(k)
        if cached is not None:
            return cached
    # $in query
    results = list(Quote.objects(__raw__={"tags": {"$in": parts}}))
    simple = quotes_to_simple(results)
    if use_cache:
        cache_set(k, simple)
    return simple

def print_results(results):
    if not results:
        print("[+] No results")
        return
    for i, r in enumerate(results,1):
        print(f"#{i}")
        print(f"Author: {r['author']}")
        if r.get("tags"):
            print("Tags: " + ", ".join(r["tags"]))
        print("Quote:")
        print(r["quote"])
        print("-"*40)

def repl():
    init_db()
    print("Interactive quote search. Commands:")
    print(" name:<value>    tag:<value>    tags:tag1,tag2    load_authors    load_quotes    exit")
    while True:
        try:
            cmd = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not cmd:
            continue
        if cmd.lower() == "exit":
            break
        if cmd.lower() == "load_authors":
            from project.load_authors import load_authors
            load_authors()
            continue
        if cmd.lower() == "load_quotes":
            from project.load_quotes import load_quotes
            load_quotes()
            continue
        if ":" not in cmd:
            print("Bad format. Use key:value")
            continue
        k, v = cmd.split(":",1)
        k=k.strip().lower(); v=v.strip()
        if not v:
            print("Empty value.")
            continue
        if k=="name":
            res = search_by_name(v)
            print_results(res)
        elif k=="tag":
            res = search_by_tag(v)
            print_results(res)
        elif k=="tags":
            res = search_by_tags_list(v)
            print_results(res)
        else:
            print("Unknown key.")

if __name__ == "__main__":
    repl()
