/**
 * app.js
 * ------
 * Private AI Workflow Automation — Frontend Logic
 * Communicates with the FastAPI backend via fetch().
 * No external libraries. No API keys. 100% local.
 */

const API = 'http://localhost:8000';

// ─── State ──────────────────────────────────────
let selectedEmailId = null;   // currently selected email row
let allEmails       = [];     // cached email list
let isEditing       = false;  // draft edit mode flag

// ─── On Page Load ───────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  loadDashboard();
  loadEmails();

  // Sidebar nav highlight
  document.querySelectorAll('.nav-item[data-section]').forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      document.querySelectorAll('.nav-item').forEach(l => l.classList.remove('active'));
      link.classList.add('active');
    });
  });
});

// ════════════════════════════════════════════════
// TOAST NOTIFICATION
// ════════════════════════════════════════════════
function showToast(message, type = 'default') {
  const toast = document.getElementById('toast');
  toast.textContent = message;
  toast.className = `toast show ${type}`;
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => {
    toast.className = 'toast';
  }, 3500);
}

// ════════════════════════════════════════════════
// DASHBOARD STATS
// ════════════════════════════════════════════════
async function loadDashboard() {
  try {
    const res  = await fetch(`${API}/api/dashboard`);
    const data = await res.json();

    document.getElementById('stat-emails').textContent    = data.emails_processed;
    document.getElementById('stat-drafts').textContent    = data.draft_replies;
    document.getElementById('stat-invoices').textContent  = data.invoices_extracted;

    const timeEl = document.getElementById('stat-time');
    timeEl.innerHTML = `${data.time_saved}<span class="stat-unit">hrs</span>`;

    // Change sub-labels based on real data
    setChangeLabel('stat-emails-change',   data.emails_processed, 'emails processed');
    setChangeLabel('stat-drafts-change',   data.draft_replies,    'draft replies ready');
    setChangeLabel('stat-invoices-change', data.invoices_extracted,'invoices extracted');
    document.getElementById('stat-time-change').textContent =
      data.time_saved > 0 ? `+${data.time_saved} hrs saved locally` : 'No data yet';

    // Render activity log
    renderActivity(data.recent_activity || []);

    // Show notification dot if there's activity
    if ((data.recent_activity || []).length > 0) {
      document.getElementById('notif-dot').classList.add('visible');
    }
  } catch (err) {
    console.warn('Dashboard load failed:', err.message);
  }
}

function setChangeLabel(id, count, label) {
  const el = document.getElementById(id);
  if (count > 0) {
    el.textContent = `↑ ${count} ${label}`;
    el.className = 'stat-change positive';
  } else {
    el.textContent = 'No data yet — click Process New Files';
    el.className = 'stat-change neutral';
  }
}

// ════════════════════════════════════════════════
// ACTIVITY LOG
// ════════════════════════════════════════════════
function renderActivity(activities) {
  const list = document.getElementById('activity-list');
  if (!activities.length) {
    list.innerHTML = '<li class="activity-empty">No activity yet.</li>';
    return;
  }

  list.innerHTML = activities.map((a, i) => {
    const timeLabel = formatRelativeTime(a.created_at);
    const icon = getActivityIcon(a.message);
    return `
      <li class="activity-item">
        <div class="activity-icon">${icon}</div>
        <div class="activity-text">
          <div class="activity-time">${timeLabel}</div>
          <div class="activity-message">${escHtml(a.message)}</div>
        </div>
      </li>
    `;
  }).join('');
}

function getActivityIcon(message) {
  const m = message.toLowerCase();
  if (m.includes('invoice'))
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>`;
  if (m.includes('approved'))
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><polyline points="20 6 9 17 4 12"/></svg>`;
  if (m.includes('regenerat'))
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 .49-5.1L1 10"/></svg>`;
  if (m.includes('exported') || m.includes('csv'))
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>`;
  // default: email
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 7 10-7"/></svg>`;
}

function formatRelativeTime(isoString) {
  if (!isoString) return 'Just now';
  try {
    const date = new Date(isoString + (isoString.endsWith('Z') ? '' : 'Z'));
    const diffMs  = Date.now() - date.getTime();
    const diffMin = Math.floor(diffMs / 60000);
    if (diffMin < 1)  return 'Just now';
    if (diffMin < 60) return `${diffMin} min${diffMin > 1 ? 's' : ''} ago`;
    const diffHr = Math.floor(diffMin / 60);
    if (diffHr < 24)  return `${diffHr} hr${diffHr > 1 ? 's' : ''} ago`;
    return date.toLocaleDateString();
  } catch { return 'Just now'; }
}

// ════════════════════════════════════════════════
// EMAIL TABLE
// ════════════════════════════════════════════════
async function loadEmails() {
  try {
    const res  = await fetch(`${API}/api/emails`);
    const data = await res.json();
    allEmails  = data.emails || [];
    renderEmailTable(allEmails.slice(0, 8)); // show latest 8 in queue
  } catch (err) {
    console.warn('Email load failed:', err.message);
  }
}

function renderEmailTable(emails) {
  const tbody = document.getElementById('email-table-body');
  if (!emails.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="empty-state">
      Click <strong>Process New Files</strong> to classify emails.
    </td></tr>`;
    return;
  }

  tbody.innerHTML = emails.map(email => {
    const senderShort  = email.sender.length > 28 ? email.sender.slice(0, 28) + '…' : email.sender;
    const subjectShort = (email.subject || '').length > 35 ? email.subject.slice(0, 35) + '…' : email.subject;
    const selected     = email.id === selectedEmailId ? 'selected' : '';
    const priorityClass= `priority-${email.priority || 'Low'}`;
    const priorityIcon = email.priority === 'High' ? '❗ ' : '';

    return `
      <tr class="${selected}" onclick="selectEmail(${email.id})" id="row-${email.id}">
        <td>
          <div class="sender-name">${escHtml(senderShort)}</div>
          <div class="sender-preview">${escHtml(subjectShort)}</div>
        </td>
        <td><span class="cat-badge cat-${email.category}">${escHtml(email.category)}</span></td>
        <td><span class="${priorityClass}">${priorityIcon}${escHtml(email.priority || 'Low')}</span></td>
        <td><span class="status-badge status-${email.status || 'Pending'}">${escHtml(email.status || 'Pending')}</span></td>
      </tr>
    `;
  }).join('');
}

function selectEmail(emailId) {
  selectedEmailId = emailId;
  isEditing = false;

  // Highlight selected row
  document.querySelectorAll('#email-table-body tr').forEach(r => r.classList.remove('selected'));
  const row = document.getElementById(`row-${emailId}`);
  if (row) row.classList.add('selected');

  // Find email in cache
  const email = allEmails.find(e => e.id === emailId);
  if (!email) return;

  // Populate draft panel
  document.getElementById('draft-subject').textContent = email.subject || '—';

  const catBadge = document.getElementById('draft-category-badge');
  catBadge.textContent  = email.category;
  catBadge.className    = `category-badge cat-badge cat-${email.category}`;

  const draftBody = document.getElementById('draft-body');
  draftBody.textContent = email.draft_reply || 'No draft available.';
  draftBody.contentEditable = 'false';

  // Enable action buttons (disable approve if already approved)
  const approved = email.status === 'Approved';
  document.getElementById('approve-btn').disabled = approved;
  document.getElementById('edit-btn').disabled    = false;
  document.getElementById('regen-btn').disabled   = false;

  if (approved) {
    document.getElementById('approve-btn').textContent = '✓ Approved';
  } else {
    document.getElementById('approve-btn').innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="14" height="14">
        <polyline points="20 6 9 17 4 12"/>
      </svg> Approve`;
  }
}

// ════════════════════════════════════════════════
// PROCESS NEW FILES  (main CTA button)
// ════════════════════════════════════════════════
async function processNewFiles() {
  const btn = document.getElementById('process-btn');
  btn.disabled   = true;
  btn.innerHTML  = `<span class="spinner"></span> Processing…`;

  try {
    const res  = await fetch(`${API}/api/process-emails`, { method: 'POST' });
    const data = await res.json();

    if (!res.ok) throw new Error(data.detail || 'Unknown error');

    allEmails = data.emails || [];
    renderEmailTable(allEmails.slice(0, 8));

    // Auto-select first non-spam email to show a draft
    const first = allEmails.find(e => e.category !== 'Spam');
    if (first) selectEmail(first.id);

    showToast(`✓ Processed ${data.processed} emails successfully`, 'success');
    await loadDashboard();
  } catch (err) {
    showToast(`✗ ${err.message}`, 'error');
  } finally {
    btn.disabled  = false;
    btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="16" height="16"><polygon points="5 3 19 12 5 21 5 3"/></svg> Process New Files`;
  }
}

// ════════════════════════════════════════════════
// DRAFT ACTIONS
// ════════════════════════════════════════════════

/** Approve the currently selected draft */
async function approveDraft() {
  if (!selectedEmailId) return;

  const btn = document.getElementById('approve-btn');
  btn.disabled  = true;
  btn.innerHTML = `<span class="spinner"></span> Approving…`;

  try {
    const res  = await fetch(`${API}/api/approve-reply`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ email_id: selectedEmailId }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Approval failed');

    // Update local cache
    const email = allEmails.find(e => e.id === selectedEmailId);
    if (email) email.status = 'Approved';

    renderEmailTable(allEmails.slice(0, 8));
    selectEmail(selectedEmailId); // re-render draft panel

    showToast('✓ Draft approved successfully', 'success');
    await loadDashboard();
  } catch (err) {
    showToast(`✗ ${err.message}`, 'error');
    btn.disabled  = false;
    btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="14" height="14"><polyline points="20 6 9 17 4 12"/></svg> Approve`;
  }
}

/** Toggle inline edit mode for the draft body */
function editDraft() {
  const draftBody = document.getElementById('draft-body');
  const editBtn   = document.getElementById('edit-btn');
  isEditing = !isEditing;

  if (isEditing) {
    draftBody.contentEditable = 'true';
    draftBody.focus();
    // Move cursor to end
    const range = document.createRange();
    const sel   = window.getSelection();
    range.selectNodeContents(draftBody);
    range.collapse(false);
    sel.removeAllRanges();
    sel.addRange(range);
    editBtn.textContent = 'Save';
    editBtn.style.background    = 'rgba(36,107,106,.08)';
    editBtn.style.borderColor   = '#246B6A';
    editBtn.style.color         = '#246B6A';
  } else {
    draftBody.contentEditable = 'false';
    editBtn.textContent = 'Edit';
    editBtn.style.background  = '';
    editBtn.style.borderColor = '';
    editBtn.style.color       = '';
    showToast('Draft saved locally', 'success');
  }
}

/** Ask backend to regenerate a fresh draft reply */
async function regenerateDraft() {
  if (!selectedEmailId) return;

  const btn = document.getElementById('regen-btn');
  btn.disabled = true;
  btn.style.transform = 'rotate(360deg)';
  btn.style.transition = 'transform 0.5s';

  try {
    const res  = await fetch(`${API}/api/regenerate-reply`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ email_id: selectedEmailId }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Regeneration failed');

    // Update cache and re-render
    const email = allEmails.find(e => e.id === selectedEmailId);
    if (email) email.draft_reply = data.draft_reply;

    document.getElementById('draft-body').textContent = data.draft_reply;
    showToast('↺ Draft regenerated', 'success');
    await loadDashboard();
  } catch (err) {
    showToast(`✗ ${err.message}`, 'error');
  } finally {
    btn.disabled = false;
    setTimeout(() => { btn.style.transform = ''; btn.style.transition = ''; }, 600);
  }
}

// ════════════════════════════════════════════════
// INVOICE
// ════════════════════════════════════════════════
async function processInvoice() {
  const btn = document.getElementById('process-invoice-btn');
  btn.disabled  = true;
  btn.textContent = 'Extracting…';

  try {
    const res  = await fetch(`${API}/api/process-invoice`, { method: 'POST' });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Invoice processing failed');

    renderInvoice(data.invoice);
    showToast('✓ Invoice data extracted successfully', 'success');
    await loadDashboard();
  } catch (err) {
    showToast(`✗ ${err.message}`, 'error');
    btn.disabled = false;
    btn.textContent = 'Process Invoice';
  } finally {
    if (!btn.disabled) return;   // already re-enabled on error
    btn.disabled    = false;
    btn.textContent = 'Process Invoice';
  }
}

function renderInvoice(inv) {
  const content = document.getElementById('invoice-content');
  const actions = document.getElementById('invoice-actions');

  content.innerHTML = `
    <div class="invoice-vendor-row">
      <div>
        <div class="invoice-vendor-label">Vendor</div>
        <div class="invoice-vendor-name">${escHtml(inv.vendor || '—')}</div>
      </div>
    </div>

    <div class="invoice-grid">
      <div class="invoice-field">
        <label>Invoice #</label>
        <span>${escHtml(inv.invoice_number || '—')}</span>
      </div>
      <div class="invoice-field">
        <label>Date</label>
        <span>${escHtml(inv.date || '—')}</span>
      </div>
      <div class="invoice-field">
        <label>Subtotal</label>
        <span>${escHtml(inv.subtotal || '—')}</span>
      </div>
      <div class="invoice-field">
        <label>Tax</label>
        <span>${escHtml(inv.tax || '—')}</span>
      </div>
    </div>

    <div class="invoice-total-row">
      <span class="invoice-total-label">Total Amount Due</span>
      <span class="invoice-total-value">${escHtml(inv.total || '—')}</span>
    </div>

    <div class="invoice-status-row">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15">
        <polyline points="20 6 9 17 4 12"/>
      </svg>
      Ready for Export &nbsp;·&nbsp; ${escHtml(inv.status || 'Pending')}
    </div>
  `;

  actions.style.display = 'block';
}

async function exportCSV() {
  try {
    const res  = await fetch(`${API}/api/export-invoice-csv`, { method: 'POST' });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'CSV export failed');

    showToast(`✓ CSV exported → data/exports/invoice_export.csv`, 'success');
    await loadDashboard();
  } catch (err) {
    showToast(`✗ ${err.message}`, 'error');
  }
}

// ════════════════════════════════════════════════
// MODALS
// ════════════════════════════════════════════════
function showAllEmails() {
  const modal = document.getElementById('emails-modal');
  const body  = document.getElementById('emails-modal-body');
  modal.classList.add('open');

  if (!allEmails.length) {
    body.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:24px;">No emails processed yet. Click <strong>Process New Files</strong> first.</p>';
    return;
  }

  body.innerHTML = `
    <table class="email-table" style="width:100%">
      <thead>
        <tr>
          <th>#</th>
          <th>Sender</th>
          <th>Subject</th>
          <th>Category</th>
          <th>Priority</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        ${allEmails.map(e => `
          <tr>
            <td style="color:var(--text-muted);font-size:11px">${e.id}</td>
            <td><div class="sender-name">${escHtml(e.sender)}</div></td>
            <td style="font-size:12px;color:var(--text-secondary)">${escHtml(e.subject)}</td>
            <td><span class="cat-badge cat-${e.category}">${escHtml(e.category)}</span></td>
            <td><span class="priority-${e.priority}">${escHtml(e.priority)}</span></td>
            <td><span class="status-badge status-${e.status}">${escHtml(e.status)}</span></td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

async function showSecurityLogs() {
  const modal = document.getElementById('security-modal');
  const list  = document.getElementById('security-log-list');
  modal.classList.add('open');
  list.innerHTML = '<p style="color:var(--text-muted);font-size:13px">Loading logs…</p>';

  try {
    const res  = await fetch(`${API}/api/dashboard`);
    const data = await res.json();
    const logs = data.recent_activity || [];

    if (!logs.length) {
      list.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:24px;">No activity logged yet.</p>';
      return;
    }

    list.innerHTML = logs.map(log => `
      <div class="log-item">
        <div class="log-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          </svg>
        </div>
        <div>
          <div class="log-msg">${escHtml(log.message)}</div>
          <div class="log-time">${formatRelativeTime(log.created_at)} &nbsp;·&nbsp; Processed locally — no data sent externally</div>
        </div>
      </div>
    `).join('');
  } catch (err) {
    list.innerHTML = `<p style="color:var(--error)">Failed to load logs: ${err.message}</p>`;
  }
}

function closeModal(id) {
  document.getElementById(id).classList.remove('open');
}

// Close modals on Escape key
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-overlay.open').forEach(m => m.classList.remove('open'));
  }
});

// ─── Utility ─────────────────────────────────────
function escHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
