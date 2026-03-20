# Blockchain Protected Ledger System

This is a web-based ledger system using Flask, MySQL, and SHA-256 blockchain protection.

## Setup

1. Install MySQL and create a database.

2. Update DB_CONFIG in db_setup.py, blockchain.py, and app.py with your MySQL credentials.

3. Run `python db_setup.py` to create the database and table.

4. Install dependencies: `pip install -r requirements.txt`

5. Run the app: `python app.py`

6. Open http://127.0.0.1:5000/ in your browser.

## Features

- Append-only ledger: No updates, modifications, or deletions.

- Each entry is hashed with SHA-256, chained to previous entries.

- Web interface to insert and view entries.