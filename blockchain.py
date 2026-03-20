import hashlib
import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'password',
    'database': 'ledger_db'
}

def get_previous_hash():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("SELECT hash FROM ledger ORDER BY id DESC LIMIT 1")
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0] if result else "0" * 64  # Genesis hash

def calculate_hash(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def create_blockchain_entry(date, transaction_id, budgetary_amount, marks, from_account, to_receiver_code, amount, ifsc_code, transaction_status, inserted_by):
    previous_hash = get_previous_hash()
    data = f"{date}{transaction_id}{budgetary_amount}{marks}{from_account}{to_receiver_code}{amount}{ifsc_code}{transaction_status}{inserted_by}{previous_hash}"
    hash_value = calculate_hash(data)
    return hash_value, previous_hash