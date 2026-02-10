import chromadb
from chromadb.config import Settings
import os

# Disable Telemetry to prevent PostHog import crash on Python < 3.9
os.environ["ANONYMIZED_TELEMETRY"] = "False"

# Initialize ChromaDB Client
# Persist data to ./chroma_db
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Get or Create Collection
collection = chroma_client.get_or_create_collection(name="reviews")

def add_project_vector(project_id: int, summary: str, metadata: dict):
    """
    Add a project summary to the vector database.
    """
    collection.add(
        documents=[summary],
        metadatas=[metadata],
        ids=[str(project_id)]
    )

def query_similar_projects(query_text: str, n_results: int = 3):
    """
    Query similar projects based on text.
    """
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results
    )
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results
    )
    return results

def clear_collection():
    """
    Clear all data from the collection.
    """
    try:
        # Get all IDs
        all_ids = collection.get()['ids']
        if all_ids:
            collection.delete(ids=all_ids)
            print(f"Deleted {len(all_ids)} items from ChromaDB.")
    except Exception as e:
        print(f"Error clearing ChromaDB: {e}")

def delete_project_vector(project_id: int):
    """
    Delete a specific project vector by ID.
    """
    try:
        collection.delete(ids=[str(project_id)])
    except Exception as e:
        print(f"Error deleting vector {project_id}: {e}")

def update_project_vector_id(old_id: int, new_id: int):
    """
    Move a vector from old_id to new_id (Get -> Delete -> Add).
    """
    try:
        # 1. Get existing data
        existing = collection.get(ids=[str(old_id)], include=["documents", "metadatas", "embeddings"])
        
        if not existing or not existing['ids']:
            print(f"Vector {old_id} not found, skipping update.")
            return

        doc = existing['documents'][0]
        meta = existing['metadatas'][0]
        
        # Safe check for embeddings (handle list vs numpy array)
        emb_data = existing.get('embeddings')
        embedding = None
        if emb_data is not None and len(emb_data) > 0:
            embedding = emb_data[0]

        # 2. Delete old
        collection.delete(ids=[str(old_id)])

        # 3. Add new
        collection.add(
            ids=[str(new_id)],
            documents=[doc],
            metadatas=[meta],
            embeddings=[embedding] if embedding else None
        )
    except Exception as e:
        print(f"Error updating vector ID {old_id} -> {new_id}: {e}")

def update_project_vector(project_id: int, summary: str, metadata: dict):
    """
    Update an existing project vector.
    """
    try:
        collection.update(
            ids=[str(project_id)],
            documents=[summary],
            metadatas=[metadata]
        )
    except Exception as e:
        print(f"Error updating vector {project_id}: {e}")
