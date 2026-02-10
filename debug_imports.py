print("Start debug_imports.py", flush=True)
import os
print("Imported os", flush=True)
import json
print("Imported json", flush=True)
try:
    print("Importing chromadb...", flush=True)
    import chromadb
    print("Imported chromadb", flush=True)
    print("Initializing client...", flush=True)
    client = chromadb.PersistentClient(path="./chroma_db")
    print("Client initialized", flush=True)
    print("Getting collection...", flush=True)
    coll = client.get_or_create_collection("reviews")
    print("Collection retrieved", flush=True)
except Exception as e:
    print(f"Error with chromadb: {e}", flush=True)

print("Importing openai...", flush=True)
try:
    from openai import OpenAI
    print("Imported openai", flush=True)
except Exception as e:
    print(f"Error with openai: {e}", flush=True)

print("Done debug_imports.py", flush=True)
