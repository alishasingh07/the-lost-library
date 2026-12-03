'use strict';

const recordBox = document.getElementById('record');
const backLink = document.getElementById('backLink');
const prevLink = document.getElementById('prevLink');
const nextLink = document.getElementById('nextLink');
const positionText = document.getElementById('positionText');

const params = new URLSearchParams(window.location.search);
const recordId = params.get('id') || '';
const query = params.get('q') || '';

function setUpNavigation() {
  const returnTo = sessionStorage.getItem('lostLibraryReturn');
  if (returnTo) backLink.href = returnTo;

  const ids = JSON.parse(sessionStorage.getItem('lostLibraryResults') || '[]');
  const position = ids.indexOf(Number(recordId));
  if (position === -1) return;

  positionText.textContent = 'Record ' + (position + 1) + ' of ' + ids.length;
  if (position > 0) {
    prevLink.href = pageUrl('document.html', { id: ids[position - 1], q: query });
    prevLink.hidden = false;
  }
  if (position < ids.length - 1) {
    nextLink.href = pageUrl('document.html', { id: ids[position + 1], q: query });
    nextLink.hidden = false;
  }
}

function showError(title, message) {
  recordBox.innerHTML =
    '<div class="state error-state">' +
      '<p class="stamp stamp-large">Missing</p>' +
      '<h2>' + escapeHtml(title) + '</h2>' +
      '<p>' + escapeHtml(message) + '</p>' +
      '<p><a class="ghost-btn" href="search.html">Go to the research terminal</a></p>' +
    '</div>';
}

function countMatches(text, words) {
  if (words.length === 0) return 0;
  const wordSet = new Set(words);
  let total = 0;
  for (const piece of text.toLowerCase().split(/[^a-z0-9]+/)) {
    if (wordSet.has(stem(piece))) total++;
  }
  return total;
}

function renderRecord(record) {

  const words = query.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w !== '').map(stem);
  const matches = countMatches(record.text, words);
  document.title = record.title + ' · THE LOST LIBRARY';

  const matchLine = words.length > 0
    ? '<p class="mono match-line">' + formatNumber(matches) + ' highlighted matches for “' + escapeHtml(query) + '”' +
      (matches > 0 ? ' · <button type="button" class="link-btn" id="firstMatchBtn">jump to the first</button>' : '') + '</p>'
    : '';

  recordBox.innerHTML =
    '<header class="record-head">' +
      '<p class="mono card-label">' + escapeHtml(record.collection_name) + ' · Record No. ' + String(record.id).padStart(3, '0') + '</p>' +
      '<span class="stamp stamp-large">Archived</span>' +
      '<h1 class="record-title">' + escapeHtml(record.title) + '</h1>' +
      (record.description ? '<p class="description">' + escapeHtml(record.description) + '</p>' : '<p class="description muted">No description recorded.</p>') +
      '<dl class="card-meta mono">' +
        '<div><dt>File</dt><dd>' + escapeHtml(record.path) + '</dd></div>' +
        '<div><dt>Date</dt><dd>' + escapeHtml(dateLabel(record)) + '</dd></div>' +
        '<div><dt>Author</dt><dd>' + escapeHtml(record.author || 'Not recorded') + '</dd></div>' +
        (record.translator ? '<div><dt>Translator</dt><dd>' + escapeHtml(record.translator) + '</dd></div>' : '') +
        '<div><dt>Length</dt><dd>' + formatNumber(record.words) + ' words</dd></div>' +
      '</dl>' +
      (record.source ? '<p class="source mono">Source: ' + escapeHtml(record.source) + '</p>' : '<p class="source mono">Source: not recorded in the file</p>') +
      matchLine +
    '</header>' +
    '<hr class="ornament" aria-hidden="true">' +
    '<div class="record-text">' + (words.length > 0 ? highlightWords(record.text, words) : escapeHtml(record.text)) + '</div>';

  const firstMatchBtn = document.getElementById('firstMatchBtn');
  if (firstMatchBtn) {
    firstMatchBtn.addEventListener('click', () => {
      const first = recordBox.querySelector('.record-text mark');
      if (first) first.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }
}

async function start() {
  setUpNavigation();
  loadArchiveStatus();

  if (!/^\d+$/.test(recordId)) {
    showError('No record chosen', 'Open a record from the search results or a collection shelf.');
    return;
  }
  const answer = await getJson(pageUrl('/api/document', { id: recordId }));
  if (!answer.ok) {
    showError('This record could not be retrieved', answer.message);
    return;
  }
  renderRecord(answer.data);
}

start();
