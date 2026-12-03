'use strict';

function escapeHtml(text) {
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function stem(word) {
  if (word.length > 3 && word.endsWith('s') && !/(ss|us|is)$/.test(word)) return word.slice(0, -1);
  return word;
}

function highlightWords(text, words) {
  const wordSet = new Set(words);
  const pieces = text.split(/([A-Za-z0-9]+)/);
  let html = '';
  for (const piece of pieces) {
    if (wordSet.has(stem(piece.toLowerCase()))) {
      html += '<mark>' + escapeHtml(piece) + '</mark>';
    } else {
      html += escapeHtml(piece);
    }
  }
  return html;
}

async function getJson(url) {
  try {
    const response = await fetch(url);
    const data = await response.json();
    if (!response.ok) {
      return { ok: false, data: data, message: data.message || 'The archive could not answer.' };
    }
    return { ok: true, data: data, message: '' };
  } catch (error) {
    showArchiveClosed();
    return { ok: false, data: null, message: 'The archive is closed — the Python server is not running.' };
  }
}

function showArchiveClosed() {
  const notice = document.getElementById('closedNotice');
  if (!notice || !notice.hidden) return;
  notice.innerHTML =
    '<strong>The archive is closed.</strong> Start the Python server from the project folder with ' +
    '<code>python3 backend/server.py</code>, then open <code>http://localhost:8000</code>.';
  notice.hidden = false;
  setStatus('closed', 'Archive offline');
}

function setStatus(state, text) {
  const status = document.getElementById('archiveStatus');
  if (!status) return;
  status.dataset.state = state;
  status.querySelector('.status-text').textContent = text;
}

function formatNumber(number) {
  return Number(number).toLocaleString('en-IN');
}

async function loadArchiveStatus() {
  const answer = await getJson('/api/status');
  if (!answer.ok) return null;
  const info = answer.data;
  if (info.error) {
    setStatus('closed', 'Archive folder missing');
    return info;
  }
  setStatus('open', formatNumber(info.documents) + ' records catalogued');
  const counter = document.getElementById('hitCounter');
  if (counter) counter.textContent = String(info.searches).padStart(6, '0');
  const footer = document.getElementById('footerMeta');
  if (footer) {
    footer.textContent = 'Holdings: ' + formatNumber(info.documents) + ' records · ' +
      formatNumber(info.words) + ' words · ' + formatNumber(info.distinct_words) + ' distinct terms';
  }
  return info;
}

function pageUrl(page, params) {
  const query = new URLSearchParams();
  for (const key in params) {
    if (params[key]) query.set(key, params[key]);
  }
  const text = query.toString();
  return text ? page + '?' + text : page;
}

function dateLabel(record) {
  return record.date ? record.date : 'Undated';
}

async function openRandomMemory(noteElement) {
  const answer = await getJson('/api/random');
  if (!answer.ok) {
    if (noteElement) noteElement.textContent = answer.message;
    return;
  }
  window.location.href = pageUrl('document.html', { id: answer.data.id });
}

const randomButton = document.getElementById('randomBtn');
if (randomButton) {
  randomButton.addEventListener('click', () => openRandomMemory(document.getElementById('randomNote')));
}
