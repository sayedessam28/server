import uuid
import os
import random
import mongo_service 
import sql_service


def simulate_ocr_run(file_path: str) -> str:
    """Simulates the OCR process and returns raw text."""
    print("   -> Running complex OCR process...")
    return "This is the raw, extracted text content from the document. The date is 2025/11/05 and the client is XYZ Corp. We found no entities yet."

def simulate_ner_run(raw_text: str) -> dict:
    """Simulates the NER (Entity Extraction) process."""
    print("   -> Running NER model...")
    return {
        "date": "2025/11/05",
        "client": "XYZ Corp",
        "doc_type": "Contract"
    }


def execute_upload_pipeline(user_id: int, folder_id: int, file_name: str, file_content_sim: str):
    """
    Executes the full pipeline from upload to database integration.
    """
    print(f"\n--- Starting Full Pipeline for: {file_name} ---")

    # 1. Setup/Local Storage (Simulation)
    local_storage_path = f"/temp_uploads/{user_id}/{file_name}"
    
    # 2. OCR Processing
    raw_text = simulate_ocr_run(local_storage_path)
    
    # 3. MongoDB Insert (Store Raw Text)
    mongo_ref_id = str(uuid.uuid4())
    print("   -> Saving raw content to MongoDB...")
    mongo_doc_id = mongo_service.insert_raw_content(mongo_ref_id, raw_text)
    
    if not mongo_doc_id:
        print("!!! PIPELINE FAILURE: Failed to get Mongo ID. (Check MongoDB Connection)")
        return

    print(f"   -> MongoDB ID obtained: {mongo_doc_id}")

    # 4. SQL Server Register (Store Metadata and the Link)
    print("   -> Registering metadata in SQL Server...")
    
    sql_doc_id = sql_service.register_document(
        filename=file_name,
        folder_id=folder_id,
        user_id=user_id,
        storage_path=local_storage_path,
        mongo_doc_id=mongo_doc_id 
    )
    
    if not sql_doc_id:
        print("!!! PIPELINE FAILURE: Failed to register in SQL Server. (Check SQL Connection)")
        return
        
    print(f"   -> SQL Document ID obtained: {sql_doc_id}")


    # 5. Entity Extraction and MongoDB Update
    print("   -> Running Entity Extraction (NER)...")
    entities = simulate_ner_run(raw_text)
    
    print("   -> Updating MongoDB with entities...")
    mongo_service.update_with_entities(mongo_doc_id, entities)
    
    # FINAL SUCCESS MESSAGE
    print("\n==============================================")
    print("PIPELINE SUCCESS: Document is now fully indexed and linked!")
    print(f"SQL Document ID: {sql_doc_id}")
    print(f"MongoDB ID: {mongo_doc_id}")
    print("==============================================")


# --- EXECUTION ---
if __name__ == "__main__":
    mongo_service.ensure_text_index() 
    
    DUMMY_USER_ID = 1 
    DUMMY_FOLDER_ID = 1
    
    execute_upload_pipeline(
        user_id=DUMMY_USER_ID,
        folder_id=DUMMY_FOLDER_ID,
        file_name="Dummy_Contract_123.pdf",
        file_content_sim="Content Simulation"
    )