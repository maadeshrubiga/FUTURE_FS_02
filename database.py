import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash

DATABASE = 'crm.db'

def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with tables and default admin."""
    # Remove existing database if it exists
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create leads table
    cursor.execute('''
        CREATE TABLE leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            source TEXT DEFAULT 'Website Contact Form',
            status TEXT DEFAULT 'new',
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create lead_notes table
    cursor.execute('''
        CREATE TABLE lead_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lead_id) REFERENCES leads (id) ON DELETE CASCADE
        )
    ''')
    
    # Create default admin user
    admin_password = generate_password_hash('admin123')
    cursor.execute(
        'INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?)',
        ('admin@leadflow.com', admin_password, 'Admin')
    )
    
    # Add sample leads
    sample_leads = [
        ('John Smith', 'john.smith@email.com', '555-123-4567', 'Website Contact Form', 'new', 'Interested in premium package'),
        ('Sarah Johnson', 'sarah.j@company.com', '555-234-5678', 'Website Contact Form', 'contacted', 'Requested demo for enterprise plan'),
        ('Mike Davis', 'mike.davis@startup.io', '555-345-6789', 'Website Contact Form', 'converted', 'Signed annual contract'),
        ('Emily Brown', 'emily.brown@design.co', '555-456-7890', 'Website Contact Form', 'new', 'Looking for design services'),
        ('Alex Wilson', 'alex.w@tech.com', '555-567-8901', 'Website Contact Form', 'contacted', 'Follow up scheduled for next week'),
    ]
    
    cursor.executemany(
        'INSERT INTO leads (name, email, phone, source, status, notes) VALUES (?, ?, ?, ?, ?, ?)',
        sample_leads
    )
    
    # Add sample notes
    cursor.execute(
        'INSERT INTO lead_notes (lead_id, content) VALUES (?, ?)',
        (1, 'Initial contact made via website form. Customer seems interested in learning more about our services.')
    )
    cursor.execute(
        'INSERT INTO lead_notes (lead_id, content) VALUES (?, ?)',
        (2, 'Scheduled a demo call for next Tuesday at 2 PM.')
    )
    cursor.execute(
        'INSERT INTO lead_notes (lead_id, content) VALUES (?, ?)',
        (3, 'Customer signed the contract! Welcome to the family!')
    )
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()
