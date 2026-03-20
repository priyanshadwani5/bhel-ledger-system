import os

from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from blockchain import create_blockchain_entry
import datetime
import logging
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key

# Configure logging
logging.basicConfig(filename='ledger.log', level=logging.INFO, format='%(asctime)s - %(message)s')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'password',
    'database': 'ledger_db'
}

class User(UserMixin):
    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email

@login_manager.user_loader
def load_user(user_id):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user:
        return User(user['id'], user['username'], user['email'])
    return None

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        hashed_password = generate_password_hash(password, method='sha256')
        
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password, email) VALUES (%s, %s, %s)", (username, hashed_password, email))
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Username already exists.', 'error')
        finally:
            cursor.close()
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            user_obj = User(user['id'], user['username'], user['email'])
            login_user(user_obj)
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ledger ORDER BY id DESC")
    entries = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', entries=entries)

@app.route('/add', methods=['POST'])
@login_required
def add_entry():
    date = request.form['date']
    transaction_id = request.form['transaction_id']
    budgetary_amount = request.form.get('budgetary_amount', 0)
    marks = request.form.get('marks', '')
    from_account = request.form['from_account']
    to_receiver_code = request.form['to_receiver_code']
    amount = request.form['amount']
    ifsc_code = request.form.get('ifsc_code', '')
    transaction_status = request.form['transaction_status']
    inserted_by = request.form['inserted_by']

    hash_value, previous_hash = create_blockchain_entry(date, transaction_id, budgetary_amount, marks, from_account, to_receiver_code, amount, ifsc_code, transaction_status, inserted_by)

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ledger (date, transaction_id, budgetary_amount, marks, from_account, to_receiver_code, amount, ifsc_code, transaction_status, inserted_by, hash, previous_hash)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (date, transaction_id, budgetary_amount, marks, from_account, to_receiver_code, amount, ifsc_code, transaction_status, inserted_by, hash_value, previous_hash))
    conn.commit()
    cursor.close()
    conn.close()

    logging.info(f"Entry added by {inserted_by}: Transaction ID {transaction_id}, Amount {amount}, Status {transaction_status}")

    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, port=port)