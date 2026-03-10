from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import sqlite3
from datetime import datetime
from werkzeug.security import check_password_hash
from database import get_db, init_db

app = Flask(__name__)
app.secret_key = 'leadflow-secret-key-2024'

# Initialize database on startup
init_db()

def login_required(f):
    """Decorator to require login for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def login_required_page(f):
    """Decorator to require login for page routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Page Routes
@app.route('/')
def index():
    """Redirect to dashboard or login."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    """Login page."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
@login_required_page
def dashboard():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/logout')
def logout():
    """Logout user."""
    session.clear()
    return redirect(url_for('login'))

# API Routes - Authentication
@app.route('/api/auth/login', methods=['POST'])
def api_login():
    """Login API endpoint."""
    data = request.get_json()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    session['user_id'] = user['id']
    session['user_email'] = user['email']
    session['user_name'] = user['name']
    
    return jsonify({
        'success': True,
        'user': {
            'id': user['id'],
            'email': user['email'],
            'name': user['name']
        }
    })

@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    """Logout API endpoint."""
    session.clear()
    return jsonify({'success': True})

@app.route('/api/auth/check', methods=['GET'])
def api_check_auth():
    """Check if user is authenticated."""
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': session['user_id'],
                'email': session['user_email'],
                'name': session['user_name']
            }
        })
    return jsonify({'authenticated': False})

# API Routes - Leads
@app.route('/api/leads', methods=['GET'])
@login_required
def get_leads():
    """Get all leads with optional filtering."""
    status = request.args.get('status')
    search = request.args.get('search', '')
    
    conn = get_db()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM leads WHERE 1=1'
    params = []
    
    if status and status != 'all':
        query += ' AND status = ?'
        params.append(status)
    
    if search:
        query += ' AND (name LIKE ? OR email LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])
    
    query += ' ORDER BY created_at DESC'
    
    cursor.execute(query, params)
    leads = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(lead) for lead in leads])

@app.route('/api/leads/<int:lead_id>', methods=['GET'])
@login_required
def get_lead(lead_id):
    """Get a single lead with notes."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    cursor.execute(
        'SELECT * FROM lead_notes WHERE lead_id = ? ORDER BY created_at DESC',
        (lead_id,)
    )
    notes = cursor.fetchall()
    conn.close()
    
    return jsonify({
        'lead': dict(lead),
        'notes': [dict(note) for note in notes]
    })

@app.route('/api/leads', methods=['POST'])
@login_required
def create_lead():
    """Create a new lead."""
    data = request.get_json()
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    source = data.get('source', 'Website Contact Form').strip()
    notes = data.get('notes', '').strip()
    
    if not name or not email:
        return jsonify({'error': 'Name and email are required'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        'INSERT INTO leads (name, email, phone, source, status, notes) VALUES (?, ?, ?, ?, ?, ?)',
        (name, email, phone, source, 'new', notes)
    )
    
    lead_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'id': lead_id})

@app.route('/api/leads/<int:lead_id>', methods=['PUT'])
@login_required
def update_lead(lead_id):
    """Update lead details."""
    data = request.get_json()
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    name = data.get('name', lead['name'])
    email = data.get('email', lead['email'])
    phone = data.get('phone', lead['phone'])
    source = data.get('source', lead['source'])
    
    cursor.execute(
        'UPDATE leads SET name = ?, email = ?, phone = ?, source = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
        (name, email, phone, source, lead_id)
    )
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/leads/<int:lead_id>', methods=['DELETE'])
@login_required
def delete_lead(lead_id):
    """Delete a lead."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    cursor.execute('DELETE FROM lead_notes WHERE lead_id = ?', (lead_id,))
    cursor.execute('DELETE FROM leads WHERE id = ?', (lead_id,))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/leads/<int:lead_id>/status', methods=['PUT'])
@login_required
def update_lead_status(lead_id):
    """Update lead status."""
    data = request.get_json()
    status = data.get('status', '').strip()
    
    if status not in ['new', 'contacted', 'converted']:
        return jsonify({'error': 'Invalid status'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    cursor.execute(
        'UPDATE leads SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
        (status, lead_id)
    )
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

# API Routes - Notes
@app.route('/api/leads/<int:lead_id>/notes', methods=['GET'])
@login_required
def get_notes(lead_id):
    """Get all notes for a lead."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    cursor.execute(
        'SELECT * FROM lead_notes WHERE lead_id = ? ORDER BY created_at DESC',
        (lead_id,)
    )
    notes = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(note) for note in notes])

@app.route('/api/leads/<int:lead_id>/notes', methods=['POST'])
@login_required
def add_note(lead_id):
    """Add a note to a lead."""
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'error': 'Note content is required'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        conn.close()
        return jsonify({'error': 'Lead not found'}), 404
    
    cursor.execute(
        'INSERT INTO lead_notes (lead_id, content) VALUES (?, ?)',
        (lead_id, content)
    )
    
    note_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'id': note_id})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
