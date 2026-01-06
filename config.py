import os
from dotenv import load_dotenv

load_dotenv()

# --- A. MongoDB (Cosmos DB) Configuration ---
COSMOS_USER = os.getenv("MONGO_USER")
COSMOS_PASS = os.getenv("MONGO_PASS")
COSMOS_HOST = os.getenv("MONGO_HOST")
COSMOS_PORT = 10260

from urllib.parse import quote_plus
COSMOS_PASS_ENCODED = quote_plus(COSMOS_PASS) if COSMOS_PASS else ""

MONGO_DATABASE_NAME = os.getenv("MONGO_DB_NAME", "sdmsdb")
MONGO_COLLECTION_NAME = "document_content"

MONGO_CONNECTION_STRING = (
    f"mongodb://{COSMOS_USER}:{COSMOS_PASS_ENCODED}@{COSMOS_HOST}:{COSMOS_PORT}/"
    "?ssl=true"
    "&tlsInsecure=true"             
    "&authMechanism=SCRAM-SHA-256"
    "&retrywrites=false"
    "&maxIdleTimeMS=120000"
    "&serverSelectionTimeoutMS=30000"
)

# --- B. SQL Server (Azure SQL) Configuration ---
SQL_SERVER_NAME = os.getenv("SQL_SERVER")
SQL_DATABASE_NAME = os.getenv("SQL_DB_NAME")
SQL_USER = os.getenv("SQL_USER")
SQL_PASSWORD = os.getenv("SQL_PASS")

SQL_CONNECTION_STRING = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={SQL_SERVER_NAME};"
    f"DATABASE={SQL_DATABASE_NAME};"
    f"UID={SQL_USER};"
    f"PWD={SQL_PASSWORD};"
    "Encrypt=yes;TrustServerCertificate=no;"
)