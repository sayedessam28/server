import pyodbc
from typing import Optional
from config import SQL_CONNECTION_STRING

def get_db_connection():
    """Establishes connection to Azure SQL Database."""
    try:
        conn = pyodbc.connect(SQL_CONNECTION_STRING)
        return conn
    except Exception as e:
        print(f"!!! SQL CONNECTION ERROR: {e}")
        return None

def register_document(filename: str, folder_id: int, user_id: int, storage_path: str, mongo_doc_id: str) -> Optional[int]:
    """
    Inserts a new document and returns the generated doc_id using OUTPUT INSERTED.
    """
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        
        sql_query = """
            INSERT INTO Documents 
            (filename, folder_id, uploaded_by_user_id, azure_blob_path, mongo_doc_id)
            OUTPUT INSERTED.doc_id
            VALUES (?, ?, ?, ?, ?)
        """
        
        cursor.execute(sql_query, (filename, folder_id, user_id, storage_path, mongo_doc_id))
        
        row = cursor.fetchone()
        new_doc_id = row[0] if row else None
            
        conn.commit()
        
        print(f"Document registered in SQL Server with ID: {new_doc_id}")
        
        return int(new_doc_id) if new_doc_id else None

    except Exception as e:
        print(f"!!! Error executing SQL Insert: {e}")
        if conn:
            conn.rollback()
        return None
    finally:
        if conn:
            conn.close()

# --- TEST AREA ---
if __name__ == "__main__":
    print("Testing SQL Connection...")
    test_conn = get_db_connection()
    if test_conn:
        print("SQL Server Connected Successfully!")
        test_conn.close()
    else:
        print("SQL Server connection FAILED.")