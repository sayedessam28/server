import pymongo
from datetime import datetime
import uuid
from typing import List, Dict
import sys 
from pymongo import MongoClient 
from config import MONGO_CONNECTION_STRING, MONGO_DATABASE_NAME, MONGO_COLLECTION_NAME 

# --- 1. Database Connection ---
client = None
db = None
document_collection = None 

try:
    client = MongoClient(MONGO_CONNECTION_STRING, uuidRepresentation='standard')
    
    client.admin.command('ping') 
    
    db = client[MONGO_DATABASE_NAME]
    document_collection = db[MONGO_COLLECTION_NAME]
    
    print("Cloud CosmosDB Connection successful.")
    
except Exception as e:
    print("Connection failed:")
    print(f"!!! Error details (MongoDB): {e}")
    
# --- 2. Index Setup ---
def ensure_text_index():
    """Ensures the Full-Text Search index is created on the raw_text field."""
    if document_collection is None: return 
    try:
        document_collection.create_index([("raw_text", "text")])
        print("Text index ensured.")
    except Exception:
        pass

# --- 3. CRUD Functions ---

def insert_raw_content(file_id: str, raw_text: str) -> str:
    """
    Inserts the raw OCR text into MongoDB.
    Returns the newly created MongoDB _id (as str) to be saved in SQL.
    """
    if document_collection is None: return None
    
    new_mongo_id = uuid.uuid4()
    document = {
        "_id": new_mongo_id,
        "file_id": uuid.UUID(file_id), # تخزين UUIDs
        "raw_text": raw_text,
        "extracted_entities": {}, 
        "created_at": datetime.now()
    }
    document_collection.insert_one(document)
    return str(new_mongo_id)

def update_with_entities(mongo_id: str, entities: Dict):
    """
    Updates the document with the extracted entities from the NER model.
    """
    if document_collection is None: return 
    
    document_collection.update_one(
        {"_id": uuid.UUID(mongo_id)},
        {"$set": {"extracted_entities": entities, "is_processed": True}}
    )
    print(f"Document {mongo_id} updated with entities.")

def full_text_search(query: str) -> List[str]:
    """
    Performs Full-Text search and returns a list of matching file_ids (str).
    """
    if document_collection is None: return []

    results = document_collection.find(
        {"$text": {"$search": query}},
        {"score": {"$meta": "textScore"}}
    ).sort([("score", {"$meta": "textScore"})])
    
    return [str(doc['file_id']) for doc in results]

def get_raw_content(file_id: str) -> str:
    """Retrieves the raw text content of a document by its file_id."""
    if document_collection is None: return ""

    document = document_collection.find_one({"file_id": uuid.UUID(file_id)})
    if document:
        return document.get("raw_text", "")
    return ""

# --- Execution Example ---
if __name__ == "__main__":
    ensure_text_index()
