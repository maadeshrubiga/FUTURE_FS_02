// Global state
let currentFilter = 'all';
let currentSearch = '';
let currentLeadId = null;

// API Helper
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        credentials: 'same-origin',
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const response = await fetch(endpoint, { ...defaultOptions, ...options });
    const data = await response.json();
    
    if (!response.ok) {
        throw new Error(data.error || 'An error occurred');
    }
    
    return data;
}

// Check authentication
async function checkAuth() {
    try {
        const data = await apiCall('/api/auth/check');
        return data.authenticated;
    } catch (error) {
        return false;
    }
}

// Logout
async function logout() {
    try {
        await apiCall('/api/auth/logout', { method: 'POST' });
        window.location.href = '/login';
    } catch (error) {
        console.error('Logout error:', error);
    }
}

// Get leads
async function getLeads() {
    const container = document.getElementById('leadsContainer');
    
    try {
        let url = '/api/leads?';
        if (currentFilter !== 'all') {
            url += `status=${currentFilter}&`;
        }
        if (currentSearch) {
            url += `search=${encodeURIComponent(currentSearch)}`;
        }
        
        const leads = await apiCall(url);
        renderLeads(leads);
    } catch (error) {
        container.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="32" cy="32" r="28" stroke="currentColor" stroke-width="2"/>
                    <path d="M32 20V36M32 44V44.01" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                </svg>
                <h3>Error loading leads</h3>
                <p>${error.message}</p>
            </div>
        `;
    }
}

// Render leads
function renderLeads(leads) {
    const container = document.getElementById('leadsContainer');
    
    if (leads.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M32 8L8 20V44L32 56L56 44V20L32 8Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M32 32V56" stroke="currentColor" stroke-width="2"/>
                    <path d="M8 20L32 32L56 20" stroke="currentColor" stroke-width="2"/>
                </svg>
                <h3>No leads found</h3>
                <p>Try adjusting your filters or add a new lead</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = leads.map(lead => `
        <div class="lead-card" data-id="${lead.id}">
            <div class="lead-card-header">
                <div>
                    <div class="lead-name">${escapeHtml(lead.name)}</div>
                    <div class="lead-email">${escapeHtml(lead.email)}</div>
                </div>
                <span class="status-badge ${lead.status}">${lead.status}</span>
            </div>
            <div class="lead-card-body">
                <div class="lead-info-item">
                    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M13 11V13C13 13.5523 12.5523 14 12 14H4C3.44772 14 3 13.5523 3 13V11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                        <rect x="1" y="3" width="14" height="9" rx="2" stroke="currentColor" stroke-width="1.5"/>
                        <path d="M5 6L8 8L11 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    <span>${escapeHtml(lead.phone || 'No phone')}</span>
                </div>
                <div class="lead-info-item">
                    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="8" cy="5" r="3" stroke="currentColor" stroke-width="1.5"/>
                        <path d="M2 14C2 11.2386 4.23858 9 7 9H9C11.7614 9 14 11.2386 14 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                    </svg>
                    <span>${escapeHtml(lead.source)}</span>
                </div>
            </div>
            <div class="lead-card-footer">
                <span class="lead-date">${formatDate(lead.created_at)}</span>
                <div class="lead-actions">
                    <button class="action-btn ${lead.status === 'converted' ? 'converted' : ''}" onclick="event.stopPropagation(); updateStatus(${lead.id}, '${lead.status === 'converted' ? 'new' : 'converted'}')" title="${lead.status === 'converted' ? 'Mark as new' : 'Mark as converted'}">
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M13.5 4.5L6 12L2.5 8.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                </div>
            </div>
        </div>
    `).join('');
    
    // Add click handlers
    document.querySelectorAll('.lead-card').forEach(card => {
        card.addEventListener('click', () => {
            openLeadModal(parseInt(card.dataset.id));
        });
    });
}

// Open lead modal
async function openLeadModal(leadId) {
    currentLeadId = leadId;
    const modal = document.getElementById('leadModal');
    
    try {
        const data = await apiCall(`/api/leads/${leadId}`);
        const lead = data.lead;
        const notes = data.notes;
        
        document.getElementById('modalTitle').textContent = 'Lead Details';
        document.getElementById('leadName').textContent = lead.name;
        document.getElementById('leadEmail').textContent = lead.email;
        document.getElementById('leadPhone').textContent = lead.phone || 'Not provided';
        document.getElementById('leadSource').textContent = lead.source;
        document.getElementById('leadCreated').textContent = formatDate(lead.created_at);
        
        const statusBadge = document.getElementById('modalStatus');
        statusBadge.textContent = lead.status;
        statusBadge.className = `status-badge ${lead.status}`;
        
        // Update status buttons
        document.querySelectorAll('.status-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.status === lead.status);
        });
        
        // Render notes
        renderNotes(notes);
        
        modal.classList.add('active');
    } catch (error) {
        alert('Error loading lead: ' + error.message);
    }
}

// Render notes
function renderNotes(notes) {
    const notesList = document.getElementById('notesList');
    
    if (notes.length === 0) {
        notesList.innerHTML = '<p style="color: var(--text-secondary); font-size: 14px;">No notes yet</p>';
        return;
    }
    
    notesList.innerHTML = notes.map(note => `
        <div class="note-item">
            <div class="note-content">${escapeHtml(note.content)}</div>
            <div class="note-date">${formatDate(note.created_at)}</div>
        </div>
    `).join('');
}

// Add note
async function addNote() {
    const noteInput = document.getElementById('noteInput');
    const content = noteInput.value.trim();
    
    if (!content) {
        alert('Please enter a note');
        return;
    }
    
    try {
        await apiCall(`/api/leads/${currentLeadId}/notes`, {
            method: 'POST',
            body: JSON.stringify({ content })
        });
        
        noteInput.value = '';
        
        // Refresh notes
        const notes = await apiCall(`/api/leads/${currentLeadId}/notes`);
        renderNotes(notes);
    } catch (error) {
        alert('Error adding note: ' + error.message);
    }
}

// Update lead status
async function updateStatus(leadId, newStatus) {
    try {
        await apiCall(`/api/leads/${leadId}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status: newStatus })
        });
        
        // Refresh leads
        getLeads();
        
        // If modal is open, refresh it
        if (currentLeadId === leadId) {
            openLeadModal(leadId);
        }
    } catch (error) {
        alert('Error updating status: ' + error.message);
    }
}

// Delete lead
async function deleteLead() {
    if (!confirm('Are you sure you want to delete this lead? This action cannot be undone.')) {
        return;
    }
    
    try {
        await apiCall(`/api/leads/${currentLeadId}`, { method: 'DELETE' });
        
        closeModal();
        getLeads();
    } catch (error) {
        alert('Error deleting lead: ' + error.message);
    }
}

// Add new lead
async function addLead(formData) {
    try {
        await apiCall('/api/leads', {
            method: 'POST',
            body: JSON.stringify(formData)
        });
        
        closeAddModal();
        getLeads();
    } catch (error) {
        alert('Error creating lead: ' + error.message);
    }
}

// Close modal
function closeModal() {
    const modal = document.getElementById('leadModal');
    modal.classList.remove('active');
    currentLeadId = null;
}

// Close add modal
function closeAddModal() {
    const modal = document.getElementById('addLeadModal');
    modal.classList.remove('active');
    document.getElementById('addLeadForm').reset();
}

// Open add modal
function openAddModal() {
    const modal = document.getElementById('addLeadModal');
    modal.classList.add('active');
}

// Utility functions
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Initialize dashboard
async function initDashboard() {
    // Check authentication
    const authenticated = await checkAuth();
    if (!authenticated) {
        window.location.href = '/login';
        return;
    }
    
    // Load user info
    try {
        const data = await apiCall('/api/auth/check');
        document.getElementById('userName').textContent = data.user.name;
        document.getElementById('userEmail').textContent = data.user.email;
        document.getElementById('userInitial').textContent = data.user.name.charAt(0).toUpperCase();
    } catch (error) {
        console.error('Error loading user info:', error);
    }
    
    // Load leads
    getLeads();
    
    // Setup event listeners
    setupEventListeners();
}

// Setup event listeners
function setupEventListeners() {
    // Logout
    document.getElementById('logoutBtn').addEventListener('click', logout);
    
    // Search
    let searchTimeout;
    document.getElementById('searchInput').addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            currentSearch = e.target.value;
            getLeads();
        }, 300);
    });
    
    // Filters
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentFilter = btn.dataset.status;
            getLeads();
        });
    });
    
    // Add lead buttons
    document.getElementById('addLeadBtn').addEventListener('click', openAddModal);
    document.getElementById('addLeadNav').addEventListener('click', (e) => {
        e.preventDefault();
        openAddModal();
    });
    
    // Close modal
    document.getElementById('closeModal').addEventListener('click', closeModal);
    document.querySelector('#leadModal .modal-overlay').addEventListener('click', closeModal);
    
    // Close add modal
    document.getElementById('closeAddModal').addEventListener('click', closeAddModal);
    document.querySelector('#addLeadModal .modal-overlay').addEventListener('click', closeAddModal);
    document.getElementById('cancelAddBtn').addEventListener('click', closeAddModal);
    
    // Status buttons
    document.querySelectorAll('.status-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            if (currentLeadId) {
                updateStatus(currentLeadId, btn.dataset.status);
            }
        });
    });
    
    // Add note
    document.getElementById('addNoteBtn').addEventListener('click', addNote);
    
    // Delete lead
    document.getElementById('deleteLeadBtn').addEventListener('click', deleteLead);
    
    // Add lead form
    document.getElementById('addLeadForm').addEventListener('submit', (e) => {
        e.preventDefault();
        
        const formData = {
            name: document.getElementById('newLeadName').value.trim(),
            email: document.getElementById('newLeadEmail').value.trim(),
            phone: document.getElementById('newLeadPhone').value.trim(),
            source: document.getElementById('newLeadSource').value,
            notes: document.getElementById('newLeadNotes').value.trim()
        };
        
        addLead(formData);
    });
    
    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeModal();
            closeAddModal();
        }
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Check if we're on the dashboard page
    if (document.getElementById('leadsContainer')) {
        initDashboard();
    }
});
