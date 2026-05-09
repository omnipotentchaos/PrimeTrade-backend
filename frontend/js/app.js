/**
 * PrimeTrade Task Manager — Frontend Application
 *
 * Vanilla JS client for the FastAPI backend.
 * Handles authentication, task CRUD, and UI state management.
 */

// ═══════════════════════════════════════════════════════════════
// Configuration
// ═══════════════════════════════════════════════════════════════
const API_BASE = 'http://localhost:8000/api/v1';

// ═══════════════════════════════════════════════════════════════
// State
// ═══════════════════════════════════════════════════════════════
let state = {
    token: localStorage.getItem('pt_token') || null,
    user: JSON.parse(localStorage.getItem('pt_user') || 'null'),
    tasks: [],
    currentPage: 1,
    totalPages: 1,
    perPage: 10,
    filters: { status: '', priority: '', search: '' },
    editingTaskId: null,
    deletingTaskId: null,
};

// ═══════════════════════════════════════════════════════════════
// DOM References
// ═══════════════════════════════════════════════════════════════
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const dom = {
    // Sections
    authSection: $('#auth-section'),
    dashSection: $('#dashboard-section'),
    // Auth
    loginCard: $('#login-card'),
    registerCard: $('#register-card'),
    loginForm: $('#login-form'),
    registerForm: $('#register-form'),
    showRegister: $('#show-register'),
    showLogin: $('#show-login'),
    // Dashboard
    userName: $('#user-name'),
    userRole: $('#user-role'),
    userAvatar: $('#user-avatar'),
    logoutBtn: $('#logout-btn'),
    // Stats
    statTotal: $('#stat-total'),
    statProgress: $('#stat-progress'),
    statDone: $('#stat-done'),
    statHigh: $('#stat-high'),
    // Toolbar
    searchInput: $('#search-input'),
    filterStatus: $('#filter-status'),
    filterPriority: $('#filter-priority'),
    addTaskBtn: $('#add-task-btn'),
    // Task List
    taskList: $('#task-list'),
    emptyState: $('#empty-state'),
    // Pagination
    pagination: $('#pagination'),
    prevPage: $('#prev-page'),
    nextPage: $('#next-page'),
    pageInfo: $('#page-info'),
    // Task Modal
    taskModal: $('#task-modal'),
    taskForm: $('#task-form'),
    taskId: $('#task-id'),
    taskTitle: $('#task-title'),
    taskDescription: $('#task-description'),
    taskPriority: $('#task-priority'),
    taskStatus: $('#task-status'),
    taskDueDate: $('#task-due-date'),
    modalTitle: $('#modal-title'),
    modalClose: $('#modal-close'),
    modalCancel: $('#modal-cancel'),
    modalSubmit: $('#modal-submit'),
    // Delete Modal
    deleteModal: $('#delete-modal'),
    deleteConfirm: $('#delete-confirm'),
    deleteCancel: $('#delete-cancel'),
    deleteModalClose: $('#delete-modal-close'),
    // Password strength
    strengthBar: $('#strength-bar'),
    regPassword: $('#reg-password'),
};

// ═══════════════════════════════════════════════════════════════
// API Helpers
// ═══════════════════════════════════════════════════════════════
async function api(endpoint, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...(state.token ? { Authorization: `Bearer ${state.token}` } : {}),
        ...options.headers,
    };

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers,
        });

        const data = await response.json().catch(() => null);

        if (!response.ok) {
            const message = data?.detail || `Error ${response.status}`;
            throw new Error(typeof message === 'object' ? JSON.stringify(message) : message);
        }

        return data;
    } catch (err) {
        if (err.message === 'Failed to fetch') {
            throw new Error('Cannot connect to server. Is the backend running?');
        }
        throw err;
    }
}

// ═══════════════════════════════════════════════════════════════
// Toast Notifications
// ═══════════════════════════════════════════════════════════════
function showToast(message, type = 'info') {
    const container = $('#toast-container');
    const toast = document.createElement('div');
    const icon = type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ';
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${icon}</span><span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('toast-exit');
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// ═══════════════════════════════════════════════════════════════
// Auth Functions
// ═══════════════════════════════════════════════════════════════
function setAuth(token, user) {
    state.token = token;
    state.user = user;
    localStorage.setItem('pt_token', token);
    localStorage.setItem('pt_user', JSON.stringify(user));
}

function clearAuth() {
    state.token = null;
    state.user = null;
    state.tasks = [];
    localStorage.removeItem('pt_token');
    localStorage.removeItem('pt_user');
}

async function handleRegister(e) {
    e.preventDefault();
    const btn = $('#register-btn');
    setLoading(btn, true);

    try {
        const data = await api('/auth/register', {
            method: 'POST',
            body: JSON.stringify({
                email: $('#reg-email').value.trim(),
                username: $('#reg-username').value.trim(),
                password: $('#reg-password').value,
                full_name: $('#reg-fullname').value.trim() || null,
            }),
        });

        setAuth(data.access_token, data.user);
        showToast('Account created successfully!', 'success');
        showDashboard();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        setLoading(btn, false);
    }
}

async function handleLogin(e) {
    e.preventDefault();
    const btn = $('#login-btn');
    setLoading(btn, true);

    try {
        const data = await api('/auth/login', {
            method: 'POST',
            body: JSON.stringify({
                email: $('#login-email').value.trim(),
                password: $('#login-password').value,
            }),
        });

        setAuth(data.access_token, data.user);
        showToast(`Welcome back, ${data.user.username}!`, 'success');
        showDashboard();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        setLoading(btn, false);
    }
}

function handleLogout() {
    clearAuth();
    showAuth();
    showToast('Signed out successfully', 'info');
}

// ═══════════════════════════════════════════════════════════════
// Navigation
// ═══════════════════════════════════════════════════════════════
function showAuth() {
    dom.authSection.hidden = false;
    dom.dashSection.hidden = true;
    dom.loginForm.reset();
    dom.registerForm.reset();
}

function showDashboard() {
    dom.authSection.hidden = true;
    dom.dashSection.hidden = false;
    updateUserInfo();
    loadTasks();
}

function updateUserInfo() {
    if (!state.user) return;
    dom.userName.textContent = state.user.full_name || state.user.username;
    dom.userRole.textContent = state.user.role;
    dom.userAvatar.textContent = (state.user.username || 'U')[0].toUpperCase();
}

// ═══════════════════════════════════════════════════════════════
// Task CRUD
// ═══════════════════════════════════════════════════════════════
async function loadTasks() {
    try {
        const params = new URLSearchParams({
            page: state.currentPage,
            per_page: state.perPage,
        });

        if (state.filters.status) params.set('status', state.filters.status);
        if (state.filters.priority) params.set('priority', state.filters.priority);
        if (state.filters.search) params.set('search', state.filters.search);

        const data = await api(`/tasks/?${params}`);
        state.tasks = data.tasks;
        state.totalPages = data.total_pages;

        renderTasks();
        updateStats(data);
        updatePagination(data);
    } catch (err) {
        if (err.message.includes('invalid') || err.message.includes('expired') || err.message.includes('Missing')) {
            clearAuth();
            showAuth();
            showToast('Session expired. Please sign in again.', 'error');
        } else {
            showToast(err.message, 'error');
        }
    }
}

function renderTasks() {
    if (state.tasks.length === 0) {
        dom.taskList.innerHTML = '';
        dom.taskList.appendChild(dom.emptyState);
        dom.emptyState.style.display = 'block';
        return;
    }

    dom.emptyState.style.display = 'none';
    dom.taskList.innerHTML = state.tasks.map((task, i) => `
        <div class="task-item ${task.is_completed ? 'completed' : ''}" 
             data-id="${task.id}" 
             style="animation-delay: ${i * 0.04}s">
            <div class="task-checkbox ${task.is_completed ? 'checked' : ''}" 
                 onclick="toggleComplete('${task.id}', ${!task.is_completed})" 
                 title="${task.is_completed ? 'Mark incomplete' : 'Mark complete'}">
            </div>
            <div class="task-item-content" onclick="openEditModal('${task.id}')">
                <div class="task-item-title">${escapeHtml(task.title)}</div>
                <div class="task-item-meta">
                    <span class="task-badge badge-priority-${task.priority}">${task.priority}</span>
                    <span class="task-badge badge-status-${task.status}">${formatStatus(task.status)}</span>
                    ${task.due_date ? `<span>📅 ${formatDate(task.due_date)}</span>` : ''}
                </div>
            </div>
            <div class="task-item-actions">
                <button class="btn-icon" onclick="openEditModal('${task.id}')" title="Edit">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                </button>
                <button class="btn-icon" onclick="openDeleteModal('${task.id}')" title="Delete" style="color:var(--danger)">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg>
                </button>
            </div>
        </div>
    `).join('');
}

async function toggleComplete(taskId, completed) {
    try {
        await api(`/tasks/${taskId}`, {
            method: 'PUT',
            body: JSON.stringify({
                is_completed: completed,
                status: completed ? 'done' : 'in_progress',
            }),
        });
        showToast(completed ? 'Task completed!' : 'Task reopened', 'success');
        loadTasks();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function openCreateModal() {
    state.editingTaskId = null;
    dom.modalTitle.textContent = 'New Task';
    dom.modalSubmit.querySelector('.btn-text').textContent = 'Create Task';
    dom.taskForm.reset();
    dom.taskId.value = '';
    dom.taskPriority.value = 'medium';
    dom.taskStatus.value = 'todo';
    dom.taskModal.hidden = false;
}

function openEditModal(taskId) {
    const task = state.tasks.find(t => t.id === taskId);
    if (!task) return;

    state.editingTaskId = taskId;
    dom.modalTitle.textContent = 'Edit Task';
    dom.modalSubmit.querySelector('.btn-text').textContent = 'Save Changes';
    dom.taskId.value = task.id;
    dom.taskTitle.value = task.title;
    dom.taskDescription.value = task.description || '';
    dom.taskPriority.value = task.priority;
    dom.taskStatus.value = task.status;
    dom.taskModal.hidden = false;
}

function closeTaskModal() {
    dom.taskModal.hidden = true;
    state.editingTaskId = null;
}

async function handleTaskSubmit(e) {
    e.preventDefault();
    const btn = dom.modalSubmit;
    setLoading(btn, true);

    const payload = {
        title: dom.taskTitle.value.trim(),
        description: dom.taskDescription.value.trim() || null,
        priority: dom.taskPriority.value,
        status: dom.taskStatus.value,
    };

    try {
        if (state.editingTaskId) {
            await api(`/tasks/${state.editingTaskId}`, {
                method: 'PUT',
                body: JSON.stringify(payload),
            });
            showToast('Task updated!', 'success');
        } else {
            await api('/tasks/', {
                method: 'POST',
                body: JSON.stringify(payload),
            });
            showToast('Task created!', 'success');
        }
        closeTaskModal();
        loadTasks();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        setLoading(btn, false);
    }
}

function openDeleteModal(taskId) {
    state.deletingTaskId = taskId;
    dom.deleteModal.hidden = false;
}

function closeDeleteModal() {
    dom.deleteModal.hidden = true;
    state.deletingTaskId = null;
}

async function handleDelete() {
    if (!state.deletingTaskId) return;

    try {
        await api(`/tasks/${state.deletingTaskId}`, { method: 'DELETE' });
        showToast('Task deleted', 'success');
        closeDeleteModal();
        loadTasks();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ═══════════════════════════════════════════════════════════════
// Stats & Pagination
// ═══════════════════════════════════════════════════════════════
async function updateStats() {
    try {
        // Fetch all tasks for stats (max 100 per backend limit)
        const all = await api('/tasks/?page=1&per_page=100');
        const tasks = all.tasks;

        dom.statTotal.textContent = all.total;
        dom.statProgress.textContent = tasks.filter(t => t.status === 'in_progress').length;
        dom.statDone.textContent = tasks.filter(t => t.status === 'done').length;
        dom.statHigh.textContent = tasks.filter(t => t.priority === 'high' || t.priority === 'critical').length;
    } catch (err) {
        console.error("Failed to load stats:", err);
    }
}

function updatePagination(data) {
    if (data.total_pages <= 1) {
        dom.pagination.hidden = true;
        return;
    }

    dom.pagination.hidden = false;
    dom.pageInfo.textContent = `Page ${data.page} of ${data.total_pages}`;
    dom.prevPage.disabled = data.page <= 1;
    dom.nextPage.disabled = data.page >= data.total_pages;
}

// ═══════════════════════════════════════════════════════════════
// Utilities
// ═══════════════════════════════════════════════════════════════
function setLoading(btn, loading) {
    const text = btn.querySelector('.btn-text');
    const loader = btn.querySelector('.btn-loader');
    if (text) text.hidden = loading;
    if (loader) loader.hidden = !loading;
    btn.disabled = loading;
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function formatStatus(status) {
    return status.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

function formatDate(dateStr) {
    const d = new Date(dateStr);
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function checkPasswordStrength(password) {
    let score = 0;
    if (password.length >= 8) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[a-z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;

    const colors = ['#ef4444', '#f97316', '#f59e0b', '#22c55e', '#10b981'];
    const widths = ['20%', '40%', '60%', '80%', '100%'];

    const idx = Math.max(0, score - 1);
    dom.strengthBar.style.width = widths[idx] || '0%';
    dom.strengthBar.style.background = colors[idx] || '#ef4444';
}

// ═══════════════════════════════════════════════════════════════
// Event Listeners
// ═══════════════════════════════════════════════════════════════
function initEventListeners() {
    // Auth toggle
    dom.showRegister.addEventListener('click', (e) => {
        e.preventDefault();
        dom.loginCard.hidden = true;
        dom.registerCard.hidden = false;
    });

    dom.showLogin.addEventListener('click', (e) => {
        e.preventDefault();
        dom.registerCard.hidden = true;
        dom.loginCard.hidden = false;
    });

    // Auth forms
    dom.loginForm.addEventListener('submit', handleLogin);
    dom.registerForm.addEventListener('submit', handleRegister);
    dom.logoutBtn.addEventListener('click', handleLogout);

    // Password strength
    dom.regPassword.addEventListener('input', (e) => {
        checkPasswordStrength(e.target.value);
    });

    // Task modal
    dom.addTaskBtn.addEventListener('click', openCreateModal);
    dom.modalClose.addEventListener('click', closeTaskModal);
    dom.modalCancel.addEventListener('click', closeTaskModal);
    dom.taskForm.addEventListener('submit', handleTaskSubmit);
    dom.taskModal.addEventListener('click', (e) => {
        if (e.target === dom.taskModal) closeTaskModal();
    });

    // Delete modal
    dom.deleteConfirm.addEventListener('click', handleDelete);
    dom.deleteCancel.addEventListener('click', closeDeleteModal);
    dom.deleteModalClose.addEventListener('click', closeDeleteModal);
    dom.deleteModal.addEventListener('click', (e) => {
        if (e.target === dom.deleteModal) closeDeleteModal();
    });

    // Filters
    let searchTimeout;
    dom.searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            state.filters.search = e.target.value.trim();
            state.currentPage = 1;
            loadTasks();
        }, 400);
    });

    dom.filterStatus.addEventListener('change', (e) => {
        state.filters.status = e.target.value;
        state.currentPage = 1;
        loadTasks();
    });

    dom.filterPriority.addEventListener('change', (e) => {
        state.filters.priority = e.target.value;
        state.currentPage = 1;
        loadTasks();
    });

    // Pagination
    dom.prevPage.addEventListener('click', () => {
        if (state.currentPage > 1) {
            state.currentPage--;
            loadTasks();
        }
    });

    dom.nextPage.addEventListener('click', () => {
        if (state.currentPage < state.totalPages) {
            state.currentPage++;
            loadTasks();
        }
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (!dom.taskModal.hidden) closeTaskModal();
            if (!dom.deleteModal.hidden) closeDeleteModal();
        }
    });
}

// ═══════════════════════════════════════════════════════════════
// Initialize
// ═══════════════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();

    if (state.token && state.user) {
        showDashboard();
    } else {
        showAuth();
    }
});
