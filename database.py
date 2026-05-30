import sqlite3
import random
import string
from datetime import datetime
from config import DATABASE_PATH

def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    
    # Deals table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id TEXT UNIQUE NOT NULL,
            buyer TEXT NOT NULL,
            buyer_chat_id INTEGER,
            seller TEXT NOT NULL,
            seller_chat_id INTEGER,
            amount INTEGER NOT NULL,
            deal_details TEXT,
            condition TEXT,
            escrow_till TEXT,
            status TEXT DEFAULT 'pending',
            buyer_confirmed INTEGER DEFAULT 0,
            seller_confirmed INTEGER DEFAULT 0,
            utr TEXT,
            payment_confirmed INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            confirmed_at TIMESTAMP,
            cancelled_at TIMESTAMP,
            release_requested_at TIMESTAMP,
            completed_at TIMESTAMP
        )
    ''')
    
    # Deal messages table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS deal_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id TEXT NOT NULL,
            chat_id INTEGER NOT NULL,
            message_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Deal status history table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS deal_status_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id TEXT NOT NULL,
            status TEXT NOT NULL,
            changed_by TEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Pending releases table (for admin)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS pending_releases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_id TEXT NOT NULL,
            seller_upi TEXT,
            requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def generate_deal_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def create_deal(buyer, seller, amount, deal_details, condition, escrow_till, buyer_chat_id=None, seller_chat_id=None):
    conn = get_db()
    deal_id = generate_deal_id()
    conn.execute('''
        INSERT INTO deals (deal_id, buyer, seller, amount, deal_details, condition, escrow_till, buyer_chat_id, seller_chat_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (deal_id, buyer.lower(), seller.lower(), amount, deal_details, condition, escrow_till, buyer_chat_id, seller_chat_id))
    conn.commit()
    
    # Add status history
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status)
        VALUES (?, ?)
    ''', (deal_id, 'created'))
    conn.commit()
    conn.close()
    return deal_id

def get_deal(deal_id):
    conn = get_db()
    deal = conn.execute('SELECT * FROM deals WHERE deal_id = ?', (deal_id,)).fetchone()
    conn.close()
    return deal

def get_pending_deal_by_user(username):
    conn = get_db()
    deal = conn.execute('''
        SELECT * FROM deals 
        WHERE (buyer = ? OR seller = ?) 
        AND status = 'pending'
        AND (buyer_confirmed = 0 OR seller_confirmed = 0)
        ORDER BY id DESC LIMIT 1
    ''', (username.lower(), username.lower())).fetchone()
    conn.close()
    return deal

def update_deal_status(deal_id, status, changed_by=None):
    conn = get_db()
    conn.execute('UPDATE deals SET status = ? WHERE deal_id = ?', (status, deal_id))
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status, changed_by)
        VALUES (?, ?, ?)
    ''', (deal_id, status, changed_by))
    conn.commit()
    conn.close()

def confirm_buyer(deal_id):
    conn = get_db()
    conn.execute('UPDATE deals SET buyer_confirmed = 1 WHERE deal_id = ?', (deal_id,))
    conn.commit()
    conn.close()

def confirm_seller(deal_id):
    conn = get_db()
    conn.execute('UPDATE deals SET seller_confirmed = 1 WHERE deal_id = ?', (deal_id,))
    conn.commit()
    conn.close()

def get_both_confirmed(deal_id):
    conn = get_db()
    row = conn.execute('SELECT buyer_confirmed, seller_confirmed FROM deals WHERE deal_id = ?', (deal_id,)).fetchone()
    conn.close()
    return row and row['buyer_confirmed'] == 1 and row['seller_confirmed'] == 1

def confirm_payment(deal_id, utr):
    conn = get_db()
    conn.execute('UPDATE deals SET payment_confirmed = 1, utr = ?, status = ? WHERE deal_id = ?', (utr, 'payment_received', deal_id))
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status)
        VALUES (?, ?)
    ''', (deal_id, 'payment_received'))
    conn.commit()
    conn.close()

def set_release_requested(deal_id):
    conn = get_db()
    conn.execute('UPDATE deals SET release_requested_at = CURRENT_TIMESTAMP, status = ? WHERE deal_id = ?', ('release_requested', deal_id))
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status)
        VALUES (?, ?)
    ''', (deal_id, 'release_requested'))
    conn.commit()
    conn.close()

def save_pending_release(deal_id, seller_upi):
    conn = get_db()
    conn.execute('INSERT INTO pending_releases (deal_id, seller_upi) VALUES (?, ?)', (deal_id, seller_upi))
    conn.commit()
    conn.close()

def get_pending_release(deal_id):
    conn = get_db()
    release = conn.execute('SELECT * FROM pending_releases WHERE deal_id = ?', (deal_id,)).fetchone()
    conn.close()
    return release

def complete_deal(deal_id):
    conn = get_db()
    conn.execute('UPDATE deals SET status = ?, completed_at = CURRENT_TIMESTAMP WHERE deal_id = ?', ('completed', deal_id))
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status)
        VALUES (?, ?)
    ''', (deal_id, 'completed'))
    conn.commit()
    conn.close()

def cancel_deal(deal_id):
    conn = get_db()
    conn.execute('UPDATE deals SET status = ?, cancelled_at = CURRENT_TIMESTAMP WHERE deal_id = ?', ('cancelled', deal_id))
    conn.execute('''
        INSERT INTO deal_status_history (deal_id, status)
        VALUES (?, ?)
    ''', (deal_id, 'cancelled'))
    conn.commit()
    conn.close()

def save_message_id(deal_id, chat_id, message_id):
    conn = get_db()
    conn.execute('''
        INSERT INTO deal_messages (deal_id, chat_id, message_id)
        VALUES (?, ?, ?)
    ''', (deal_id, chat_id, message_id))
    conn.commit()
    conn.close()

def get_all_active_deals():
    conn = get_db()
    deals = conn.execute('SELECT * FROM deals WHERE status NOT IN ("completed", "cancelled") ORDER BY id DESC').fetchall()
    conn.close()
    return deals