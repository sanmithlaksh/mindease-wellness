import os
import json
import httpx
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MindEaseSupabase")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://ewtcuvvdgfhfvcjllakx.supabase.co/rest/v1/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "sb_publishable_g5fY7vVyT7KeQcdlizfw_w_Px94e3wl")

LOCAL_STORE_PATH = os.path.join(os.path.dirname(__file__), "local_store.json")

# Initialize local JSON store structure
def init_local_store():
    if not os.path.exists(LOCAL_STORE_PATH):
        default_data = {
            "mood_logs": [],
            "journal_entries": [],
            "smartwatch_data": [],
            "bookings": []
        }
        with open(LOCAL_STORE_PATH, "w", encoding="utf-8") as f:
            json.dump(default_data, f, indent=4)

init_local_store()

def read_local_table(table_name: str):
    init_local_store()
    try:
        with open(LOCAL_STORE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get(table_name, [])
    except Exception as e:
        logger.error(f"Error reading local table {table_name}: {e}")
        return []

def write_local_table(table_name: str, records: list):
    init_local_store()
    try:
        with open(LOCAL_STORE_PATH, "r+", encoding="utf-8") as f:
            data = json.load(f)
            data[table_name] = records
            f.seek(0)
            json.dump(data, f, indent=4)
            f.truncate()
    except Exception as e:
        logger.error(f"Error writing local table {table_name}: {e}")

async def insert_row(table_name: str, row_data: dict) -> dict:
    """Inserts a row into Supabase. Falls back to local JSON if it fails."""
    # Ensure id and created_at exist for frontend rendering and sorting
    if "created_at" not in row_data:
        row_data["created_at"] = datetime.utcnow().isoformat()
    if "id" not in row_data:
        # Simple integer ID based on local records count or epoch timestamp
        local_records = read_local_table(table_name)
        row_data["id"] = len(local_records) + 1

    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    url = f"{SUPABASE_URL.rstrip('/')}/{table_name}"
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(url, json=row_data, headers=headers)
            if response.status_code in (200, 201):
                logger.info(f"Supabase: Successfully inserted row into {table_name}")
                result = response.json()
                # Also mirror to local file for backup
                local_records = read_local_table(table_name)
                local_records.append(row_data)
                write_local_table(table_name, local_records)
                return result[0] if isinstance(result, list) else result
            else:
                logger.warning(f"Supabase returned status {response.status_code} for {table_name}. Falling back to local store.")
    except Exception as e:
        logger.warning(f"Supabase connection failed for {table_name}: {e}. Falling back to local store.")

    # Fallback to local
    local_records = read_local_table(table_name)
    local_records.append(row_data)
    write_local_table(table_name, local_records)
    return row_data

async def fetch_rows(table_name: str, limit: int = 100, order_by: str = "created_at.desc") -> list:
    """Fetches rows from Supabase. Falls back to local JSON if it fails."""
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}"
    }
    # Convert PostgREST order string to standard endpoint param
    order_param = "created_at.desc"
    if order_by:
        order_param = order_by

    url = f"{SUPABASE_URL.rstrip('/')}/{table_name}?select=*&order={order_param}&limit={limit}"
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, headers=headers)
            if response.status_code == 200:
                logger.info(f"Supabase: Successfully fetched rows from {table_name}")
                return response.json()
            else:
                logger.warning(f"Supabase fetch returned status {response.status_code} for {table_name}. Returning local records.")
    except Exception as e:
        logger.warning(f"Supabase fetch failed for {table_name}: {e}. Returning local records.")

    # Fallback to local
    local_records = read_local_table(table_name)
    # Sort local records if order_by contains created_at
    if "created_at" in order_param:
        reverse = "desc" in order_param
        local_records.sort(key=lambda x: x.get("created_at", ""), reverse=reverse)
    return local_records[:limit]
