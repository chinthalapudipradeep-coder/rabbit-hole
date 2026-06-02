/* ═══════════════════════════════════════════════════
   RABBIT HOLE EXPLORER — Frontend Application
═══════════════════════════════════════════════════ */

const API = 'http://localhost:8000/api';

// ── State ──────────────────────────────────────────────
let currentTopic = null;
let sessions = [];
let searchTimeout = null;

// ── Particles ──────────────────────────────────────────
function initParticles() {
  const field = document.getElementById('particleField');
  for (let i = 0; i < 30; i++) {
    const p = document.createElement('div');
    p.className = 'particle';
    p.style.cssText = `
      left: ${Math.random() * 100}%;
      top: ${Math.random() * 100}%;
      width: ${Math.random() * 3 + 1}px;
      height: ${Math.random() * 3 + 1}px;
      animation-duration: ${Math.random() * 20 + 10}s;
      animation-delay: ${Math.random() * 10}s;
      background: ${['#7c5cfc','#fc5c9c','#5cccfc','#f5c842'][Math.floor(Math.random()*4)]};
    `;
    field.appendChild(p);
  }
}

// ── Navigation ─────────────────────────────────────────
function navigateTo(page) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(`page-${page}`)?.classList.add('active');
  document.querySelector(`[data-page="${page}"]`)?.classList.add('active');

  if (page === 'sessions')  loadSessions();
  if (page === 'topics')    loadTopics();
  if (page === 'bookmarks') loadBookmarks();
  if (page === 'stats')     loadStats();
}

document.querySelectorAll('.nav-item').forEach(btn => {
  btn.addEventListener('click', () => navigateTo(btn.dataset.page));
});

// Sidebar toggle
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar = document.getElementById('sidebar');
const mainContent = document.getElementById('mainContent');
sidebarToggle.addEventListener('click', () => {
  sidebar.classList.toggle('collapsed');
  mainContent.classList.toggle('expanded');
  sidebarToggle.textContent = sidebar.classList.contains('collapsed') ? '▶' : '◀';
});

// ── Toast ──────────────────────────────────────────────
function showToast(msg, type = '') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = `toast show ${type}`;
  setTimeout(() => t.classList.remove('show'), 3000);
}

// ── API Helpers ────────────────────────────────────────
async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(`${API}${path}`, {
      headers: { 'Content-Type': 'application/json', ...options.headers },
      ...options
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }
    return await res.json();
  } catch (e) {
    showToast(`Error: ${e.message}`, 'error');
    throw e;
  }
}

// ── Search ─────────────────────────────────────────────
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');

searchInput.addEventListener('input', () => {
  clearTimeout(searchTimeout);
  const q = searchInput.value.trim();
  if (q.length < 2) { searchResults.classList.remove('open'); return; }
  searchTimeout = setTimeout(() => performSearch(q), 400);
});

document.getElementById('searchBtn').addEventListener('click', () => {
  const q = searchInput.value.trim();
  if (q.length >= 2) performSearch(q);
});

searchInput.addEventListener('keydown', e => {
  if (e.key === 'Enter') {
    const q = searchInput.value.trim();
    if (q.length >= 2) performSearch(q);
  }
});

document.addEventListener('click', e => {
  if (!e.target.closest('.search-container')) {
    searchResults.classList.remove('open');
  }
});

async function performSearch(q) {
  searchResults.innerHTML = '<div class="search-result-item" style="color:var(--text-muted)">Searching...</div>';
  searchResults.classList.add('open');
  try {
    const data = await apiFetch(`/search/wikipedia?q=${encodeURIComponent(q)}`);
    if (!data.results || data.results.length === 0) {
      searchResults.innerHTML = '<div class="search-result-item" style="color:var(--text-muted)">No results found</div>';
      return;
    }
    searchResults.innerHTML = data.results.map(r => `
      <div class="search-result-item" data-title="${escHtml(r.title)}" data-url="${escHtml(r.url)}">
        <div class="result-title">${escHtml(r.title)}</div>
        <div class="result-desc">${escHtml(r.description)}</div>
      </div>
    `).join('');
    searchResults.querySelectorAll('.search-result-item').forEach(el => {
      el.addEventListener('click', () => {
        searchResults.classList.remove('open');
        fetchAndShowWikiSummary(el.dataset.title, el.dataset.url);
      });
    });
  } catch (e) {
    searchResults.innerHTML = '<div class="search-result-item" style="color:var(--danger)">Search failed</div>';
  }
}

async function fetchAndShowWikiSummary(title, url) {
  try {
    const data = await apiFetch(`/search/wikipedia/summary?title=${encodeURIComponent(title)}`);
    currentTopic = {
      title: data.title,
      description: data.extract || data.description || 'No description available.',
      category: 'Wikipedia',
      tags: [],
      rabbit_holes: [],
      url: url || data.url,
      image_url: data.image_url || ''
    };
    showTopicPreview(currentTopic);
  } catch (e) {
    // fallback
    currentTopic = { title, description: '', category: 'Wikipedia', tags: [], rabbit_holes: [], url };
    showTopicPreview(currentTopic);
  }
}

// ── Random Topic ───────────────────────────────────────
document.getElementById('randomBtn').addEventListener('click', async () => {
  try {
    const data = await apiFetch('/search/random');
    currentTopic = {
      title: data.title,
      description: data.description,
      category: data.category,
      tags: data.tags || [],
      rabbit_holes: data.rabbit_holes || [],
      url: ''
    };
    showTopicPreview(currentTopic);
    updateDepthBar(currentTopic.rabbit_holes.length);
  } catch (e) {}
});

// ── Topic Preview ──────────────────────────────────────
function showTopicPreview(topic) {
  document.getElementById('previewCategory').textContent = topic.category || 'Misc';
  document.getElementById('previewTitle').textContent = topic.title;
  document.getElementById('previewDesc').textContent = topic.description || 'Explore this fascinating topic!';

  const tagsEl = document.getElementById('previewTags');
  tagsEl.innerHTML = (topic.tags || []).map(t => `<span class="tag">#${t}</span>`).join('');

  const holesEl = document.getElementById('rabbitHolesList');
  holesEl.innerHTML = (topic.rabbit_holes || []).map(h =>
    `<button class="rabbit-hole-pill" onclick="exploreRabbitHole('${escHtml(h)}')">${h}</button>`
  ).join('');

  const wikiLink = document.getElementById('wikiLinkBtn');
  if (topic.url) {
    wikiLink.href = topic.url; wikiLink.style.display = '';
  } else {
    wikiLink.href = `https://en.wikipedia.org/wiki/${encodeURIComponent(topic.title)}`;
    wikiLink.style.display = '';
  }

  document.getElementById('topicPreview').style.display = 'block';
}

document.getElementById('previewClose').addEventListener('click', () => {
  document.getElementById('topicPreview').style.display = 'none';
});

window.exploreRabbitHole = function(term) {
  searchInput.value = term;
  performSearch(term);
  document.getElementById('topicPreview').style.display = 'none';
};

// ── Save Topic Modal ───────────────────────────────────
document.getElementById('saveTopicBtn').addEventListener('click', async () => {
  await loadSessionsIntoSelect();
  document.getElementById('saveModal').style.display = 'flex';
});

document.getElementById('cancelSaveBtn').addEventListener('click', () => {
  document.getElementById('saveModal').style.display = 'none';
});

document.getElementById('confirmSaveBtn').addEventListener('click', async () => {
  if (!currentTopic) return;
  const sessionId = document.getElementById('sessionSelect').value;
  const depth = parseInt(document.getElementById('depthInput').value) || 1;
  const payload = {
    title: currentTopic.title,
    description: currentTopic.description,
    url: currentTopic.url || '',
    category: currentTopic.category || '',
    tags: (currentTopic.tags || []).join(','),
    image_url: currentTopic.image_url || '',
    rabbit_depth: depth,
    interest_score: 0.0,
    session_id: sessionId ? parseInt(sessionId) : null
  };
  try {
    await apiFetch('/topics/', { method: 'POST', body: JSON.stringify(payload) });
    showToast('Topic saved!', 'success');
    document.getElementById('saveModal').style.display = 'none';
    updateDepthBar(depth);
  } catch (e) {}
});

// ── Bookmark current topic ─────────────────────────────
document.getElementById('bookmarkTopicBtn').addEventListener('click', async () => {
  if (!currentTopic) return;
  const payload = {
    title: currentTopic.title,
    url: currentTopic.url || `https://en.wikipedia.org/wiki/${encodeURIComponent(currentTopic.title)}`,
    notes: currentTopic.description?.slice(0, 200) || ''
  };
  try {
    await apiFetch('/bookmarks/', { method: 'POST', body: JSON.stringify(payload) });
    showToast('Bookmarked!', 'success');
  } catch (e) {}
});

// ── Sessions ───────────────────────────────────────────
async function loadSessions() {
  const grid = document.getElementById('sessionsGrid');
  grid.innerHTML = '<div class="loading-spinner">Loading sessions...</div>';
  try {
    sessions = await apiFetch('/sessions/');
    if (!sessions.length) {
      grid.innerHTML = '<div class="empty-state"><div class="empty-icon">🗺️</div><p>No sessions yet. Create your first exploration session!</p></div>';
      return;
    }
    grid.innerHTML = sessions.map(s => `
      <div class="session-card" data-id="${s.id}">
        <div class="session-card-title">${escHtml(s.name)}</div>
        <div class="session-card-meta">
          Started: ${fmtDate(s.created_at)}
          ${s.start_topic ? ` · <em>${escHtml(s.start_topic)}</em>` : ''}
        </div>
        <span class="session-badge badge-${s.status}">${s.status}</span>
        <div class="session-topics-count">${s.topic_count} <span>topics explored</span></div>
        <div style="display:flex;gap:8px;margin-top:16px;">
          ${s.status !== 'completed' ? `<button class="btn btn-sm btn-secondary" onclick="completeSession(${s.id})">✓ Complete</button>` : ''}
          <button class="btn btn-sm btn-danger" onclick="deleteSession(${s.id})">Delete</button>
        </div>
      </div>
    `).join('');
  } catch (e) {
    grid.innerHTML = '<div class="empty-state"><p>Failed to load sessions.</p></div>';
  }
}

async function loadSessionsIntoSelect() {
  try {
    sessions = await apiFetch('/sessions/');
    const sel = document.getElementById('sessionSelect');
    sel.innerHTML = '<option value="">-- No Session --</option>' +
      sessions.map(s => `<option value="${s.id}">${escHtml(s.name)}</option>`).join('');
    // also update filter
    const filterSel = document.getElementById('filterSession');
    filterSel.innerHTML = '<option value="">All Sessions</option>' +
      sessions.map(s => `<option value="${s.id}">${escHtml(s.name)}</option>`).join('');
  } catch (e) {}
}

document.getElementById('createSessionBtn').addEventListener('click', () => {
  document.getElementById('createSessionModal').style.display = 'flex';
});
document.getElementById('cancelCreateSessionBtn').addEventListener('click', () => {
  document.getElementById('createSessionModal').style.display = 'none';
});
document.getElementById('confirmCreateSessionBtn').addEventListener('click', async () => {
  const name = document.getElementById('sessionNameInput').value.trim();
  if (!name) { showToast('Session name is required', 'error'); return; }
  const payload = {
    name,
    start_topic: document.getElementById('sessionTopicInput').value.trim() || null,
    description: document.getElementById('sessionDescInput').value.trim() || null,
    status: 'active'
  };
  try {
    await apiFetch('/sessions/', { method: 'POST', body: JSON.stringify(payload) });
    showToast('Session created!', 'success');
    document.getElementById('createSessionModal').style.display = 'none';
    document.getElementById('sessionNameInput').value = '';
    document.getElementById('sessionTopicInput').value = '';
    document.getElementById('sessionDescInput').value = '';
    loadSessions();
  } catch (e) {}
});

window.completeSession = async function(id) {
  try {
    await apiFetch(`/sessions/${id}/complete`, { method: 'POST' });
    showToast('Session completed!', 'success');
    loadSessions();
  } catch (e) {}
};
window.deleteSession = async function(id) {
  if (!confirm('Delete this session and all its topics?')) return;
  try {
    await apiFetch(`/sessions/${id}`, { method: 'DELETE' });
    showToast('Session deleted', 'success');
    loadSessions();
  } catch (e) {}
};

// ── New Session from Explore page ──────────────────────
document.getElementById('newSessionBtn').addEventListener('click', () => {
  navigateTo('sessions');
  setTimeout(() => document.getElementById('createSessionModal').style.display = 'flex', 300);
});

// ── Topics ─────────────────────────────────────────────
async function loadTopics() {
  const grid = document.getElementById('topicsGrid');
  grid.innerHTML = '<div class="loading-spinner">Loading topics...</div>';
  await loadSessionsIntoSelect();

  const category = document.getElementById('filterCategory').value;
  const sessionId = document.getElementById('filterSession').value;
  let url = '/topics/?limit=100';
  if (category) url += `&category=${encodeURIComponent(category)}`;
  if (sessionId) url += `&session_id=${sessionId}`;

  try {
    const topics = await apiFetch(url);
    // Populate category filter
    const cats = [...new Set(topics.map(t => t.category).filter(Boolean))];
    const catSel = document.getElementById('filterCategory');
    const currentCat = catSel.value;
    catSel.innerHTML = '<option value="">All Categories</option>' +
      cats.map(c => `<option value="${c}" ${c === currentCat ? 'selected' : ''}>${escHtml(c)}</option>`).join('');

    if (!topics.length) {
      grid.innerHTML = '<div class="empty-state"><div class="empty-icon">📚</div><p>No topics saved yet. Start exploring!</p></div>';
      return;
    }
    grid.innerHTML = topics.map(t => `
      <div class="topic-card">
        <div class="topic-card-header">
          <div class="topic-card-title">${escHtml(t.title)}</div>
          <span class="topic-depth-badge">🐇×${t.rabbit_depth}</span>
        </div>
        <div class="topic-card-desc">${escHtml(t.description || '')}</div>
        <div class="preview-tags">${(t.tags || '').split(',').filter(Boolean).map(tag => `<span class="tag">#${escHtml(tag.trim())}</span>`).join('')}</div>
        <div class="topic-card-footer">
          <span class="topic-card-cat">${escHtml(t.category || 'Misc')}</span>
          <span class="topic-card-date">${fmtDate(t.created_at)}</span>
        </div>
        <div class="topic-card-actions">
          ${t.url ? `<a class="btn btn-sm btn-ghost" href="${escHtml(t.url)}" target="_blank">📖 Read</a>` : ''}
          <button class="btn btn-sm btn-danger" onclick="deleteTopic(${t.id})">Delete</button>
        </div>
      </div>
    `).join('');
  } catch (e) {
    grid.innerHTML = '<div class="empty-state"><p>Failed to load topics.</p></div>';
  }
}

window.deleteTopic = async function(id) {
  if (!confirm('Delete this topic?')) return;
  try {
    await apiFetch(`/topics/${id}`, { method: 'DELETE' });
    showToast('Topic deleted', 'success');
    loadTopics();
  } catch (e) {}
};

document.getElementById('filterCategory').addEventListener('change', loadTopics);
document.getElementById('filterSession').addEventListener('change', loadTopics);

// ── Bookmarks ──────────────────────────────────────────
async function loadBookmarks() {
  const list = document.getElementById('bookmarksList');
  list.innerHTML = '<div class="loading-spinner">Loading bookmarks...</div>';
  try {
    const bookmarks = await apiFetch('/bookmarks/?limit=100');
    if (!bookmarks.length) {
      list.innerHTML = '<div class="empty-state"><div class="empty-icon">🔖</div><p>No bookmarks yet.</p></div>';
      return;
    }
    list.innerHTML = bookmarks.map(b => `
      <div class="bookmark-item">
        <div class="bookmark-icon">🔖</div>
        <div class="bookmark-content">
          <div class="bookmark-title">${escHtml(b.title)}</div>
          <div class="bookmark-url">${escHtml(b.url)}</div>
          ${b.notes ? `<div class="bookmark-notes">${escHtml(b.notes)}</div>` : ''}
        </div>
        <div class="bookmark-actions">
          <a class="btn btn-sm btn-ghost" href="${escHtml(b.url)}" target="_blank">Open</a>
          <button class="btn btn-sm btn-danger" onclick="deleteBookmark(${b.id})">✕</button>
        </div>
      </div>
    `).join('');
  } catch (e) {
    list.innerHTML = '<div class="empty-state"><p>Failed to load bookmarks.</p></div>';
  }
}

document.getElementById('addBookmarkBtn').addEventListener('click', () => {
  document.getElementById('addBookmarkModal').style.display = 'flex';
});
document.getElementById('cancelAddBookmarkBtn').addEventListener('click', () => {
  document.getElementById('addBookmarkModal').style.display = 'none';
});
document.getElementById('confirmAddBookmarkBtn').addEventListener('click', async () => {
  const title = document.getElementById('bmTitleInput').value.trim();
  const url   = document.getElementById('bmUrlInput').value.trim();
  if (!title || !url) { showToast('Title and URL are required', 'error'); return; }
  const payload = { title, url, notes: document.getElementById('bmNotesInput').value.trim() || null };
  try {
    await apiFetch('/bookmarks/', { method: 'POST', body: JSON.stringify(payload) });
    showToast('Bookmark saved!', 'success');
    document.getElementById('addBookmarkModal').style.display = 'none';
    document.getElementById('bmTitleInput').value = '';
    document.getElementById('bmUrlInput').value = '';
    document.getElementById('bmNotesInput').value = '';
    loadBookmarks();
  } catch (e) {}
});

window.deleteBookmark = async function(id) {
  try {
    await apiFetch(`/bookmarks/${id}`, { method: 'DELETE' });
    showToast('Bookmark deleted', 'success');
    loadBookmarks();
  } catch (e) {}
};

// ── Stats ──────────────────────────────────────────────
async function loadStats() {
  try {
    const [topics, sessions, bookmarks, catStats, depthStats] = await Promise.all([
      apiFetch('/topics/?limit=1000'),
      apiFetch('/sessions/'),
      apiFetch('/bookmarks/?limit=1000'),
      apiFetch('/topics/stats/categories'),
      apiFetch('/topics/stats/depth'),
    ]);

    document.getElementById('statTopics').textContent = topics.length;
    document.getElementById('statSessions').textContent = sessions.length;
    document.getElementById('statBookmarks').textContent = bookmarks.length;

    const avgDepth = topics.length
      ? (topics.reduce((a, t) => a + (t.rabbit_depth || 1), 0) / topics.length).toFixed(1)
      : 0;
    document.getElementById('statDepth').textContent = avgDepth;
    updateDepthBar(Math.round(parseFloat(avgDepth)));

    renderBarChart('categoryChart', catStats, 'category', 'count');
    renderBarChart('depthChart', depthStats.map(d => ({ label: `Depth ${d.depth}`, count: d.count })), 'label', 'count');
  } catch (e) {}
}

function renderBarChart(id, data, labelKey, countKey) {
  const el = document.getElementById(id);
  if (!data || !data.length) { el.innerHTML = '<p style="color:var(--text-muted);font-size:13px">No data yet.</p>'; return; }
  const max = Math.max(...data.map(d => d[countKey]));
  el.innerHTML = data.map(d => `
    <div class="bar-row">
      <span class="bar-label">${escHtml(String(d[labelKey] || 'Unknown'))}</span>
      <div class="bar-track">
        <div class="bar-fill" style="width:${max ? (d[countKey] / max * 100) : 0}%">
          <span class="bar-count">${d[countKey]}</span>
        </div>
      </div>
    </div>
  `).join('');
}

// ── Depth Bar ──────────────────────────────────────────
function updateDepthBar(depth) {
  const pct = Math.min(100, (depth / 10) * 100);
  document.getElementById('depthFill').style.width = pct + '%';
  document.getElementById('depthValue').textContent = depth;
}

// ── Utilities ──────────────────────────────────────────
function escHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function fmtDate(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
}

// ── Init ───────────────────────────────────────────────
initParticles();
loadSessionsIntoSelect();
