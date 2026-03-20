import mysql.connector

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change to your MySQL username
    'password': 'password',  # Change to your MySQL password
    'database': 'ledger_db'
}

def create_database():
    conn = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS ledger_db")
    conn.commit()
    cursor.close()
    conn.close()

def create_table():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ledger (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATE NOT NULL,
            transaction_id VARCHAR(255) NOT NULL,
            budgetary_amount DECIMAL(10,2),
            marks VARCHAR(255),
            from_account VARCHAR(255) NOT NULL,
            to_receiver_code VARCHAR(255) NOT NULL,
            amount DECIMAL(10,2) NOT NULL,
            ifsc_code VARCHAR(11),
            transaction_status ENUM('success', 'fail') NOT NULL,
            inserted_by VARCHAR(255) NOT NULL,
            hash VARCHAR(64) NOT NULL,
            previous_hash VARCHAR(64)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

if __name__ == "__main__":
    create_database()
    create_table()
    print("Database and table created successfully.")