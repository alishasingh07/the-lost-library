'use strict';

const searchForm = document.getElementById('searchForm');
const queryInput = document.getElementById('queryInput');
const sortSelect = document.getElementById('sortSelect');
const collectionSelect = document.getElementById('collectionSelect');
const queryLine = document.getElementById('queryLine');
const resultCounter = document.getElementById('resultCounter');
const resultsBox = document.getElementById('results');

const SUGGESTIONS = ['orkut', 'chhota bheem', 'humpty dumpty', 'two roads diverged', 'temple run', 'beyblade'];

function readAddress() {
  const params = new URLSearchParams(window.location.search);
  return {
    q: params.get('q') || '',
    sort: params.get('sort') || 'relevance',
    collection: params.get('collection') || 'all',
  };
}

function writeAddress(state) {
  const url = pageUrl('search.html', {
    q: state.q,
    sort: state.sort !== 'relevance' ? state.sort : '',
    collection: state.collection !== 'all' ? state.collection : '',
  });
  history.pushState(null, '', url);
}

function currentState() {
  return { q: queryInput.value.trim(), sort: sortSelect.value, collection: collectionSelect.value };
}

function showLoading() {
  resultsBox.innerHTML =
    '<div class="state"><div class="drawer-bar"><span></span></div>' +
    '<p class="mono">Searching the card catalogue…</p></div>';
}

function showEmptyShelf() {
  queryLine.textContent = '';
  resultCounter.textContent = '';
  const chips = SUGGESTIONS.map((word) =>
    '<a class="chip" href="' + pageUrl('search.html', { q: word }) + '">' + escapeHtml(word) + '</a>').join('');
  resultsBox.innerHTML =
    '<div class="state empty-shelf">' +
      '<div class="shelf" aria-hidden="true"><span></span><span></span><span></span></div>' +
      '<h2>The shelves are waiting.</h2>' +
      '<p>Type a word or phrase above, or pull one of these cards from the drawer:</p>' +
      '<p class="chips">' + chips + '</p>' +
    '</div>';
}

function showMessage(title, message) {
  resultsBox.innerHTML =
    '<div class="state error-state">' +
      '<p class="stamp stamp-large">Not found</p>' +
      '<h2>' + escapeHtml(title) + '</h2>' +
      '<p>' + escapeHtml(message) + '</p>' +
    '</div>';
}

function animateCounter(total, label) {
  let shown = 0;
  const step = Math.max(1, Math.ceil(total / 20));
  const timer = setInterval(() => {
    shown = Math.min(total, shown + step);
    resultCounter.textContent = formatNumber(shown) + ' ' + label;
    if (shown >= total) clearInterval(timer);
  }, 25);
}

function resultCard(result, words, position) {
  const link = pageUrl('document.html', { id: result.id, q: words.join(' ') });
  return (
    '<article class="result-card">' +
      '<div class="card-tab mono">' + escapeHtml(result.collection_name) + '</div>' +
      '<div class="card-head">' +
        '<p class="mono call-no">No. ' + String(position).padStart(3, '0') + ' · relevance ' + result.score.toFixed(2) +
          (result.phrase ? ' · exact phrase' : '') + '</p>' +
        '<span class="stamp">Archived</span>' +
      '</div>' +
      '<h2 class="result-title"><a href="' + link + '">' + escapeHtml(result.title) + '</a></h2>' +
      (result.description ? '<p class="description">' + escapeHtml(result.description) + '</p>' : '') +
      '<dl class="card-meta mono">' +
        '<div><dt>File</dt><dd>' + escapeHtml(result.filename) + '</dd></div>' +
        '<div><dt>Date</dt><dd>' + escapeHtml(dateLabel(result)) + '</dd></div>' +
        '<div><dt>Matches</dt><dd>' + formatNumber(result.occurrences) + '</dd></div>' +
        '<div><dt>Source</dt><dd>' + escapeHtml(result.source_short || 'Not recorded') + '</dd></div>' +
      '</dl>' +
      '<p class="excerpt">' + highlightWords(result.snippet, words) + '</p>' +
      '<a class="inspect" href="' + link + '">Inspect the record →</a>' +
    '</article>'
  );
}

function browseCard(record, position) {
  return (
    '<article class="result-card">' +
      '<div class="card-tab mono">' + escapeHtml(record.collection_name) + '</div>' +
      '<div class="card-head">' +
        '<p class="mono call-no">No. ' + String(position).padStart(3, '0') + '</p>' +
        '<span class="stamp">Archived</span>' +
      '</div>' +
      '<h2 class="result-title"><a href="' + pageUrl('document.html', { id: record.id }) + '">' + escapeHtml(record.title) + '</a></h2>' +
      (record.description ? '<p class="description">' + escapeHtml(record.description) + '</p>' : '') +
      '<dl class="card-meta mono">' +
        '<div><dt>File</dt><dd>' + escapeHtml(record.filename) + '</dd></div>' +
        '<div><dt>Date</dt><dd>' + escapeHtml(dateLabel(record)) + '</dd></div>' +
        '<div><dt>Words</dt><dd>' + formatNumber(record.words) + '</dd></div>' +
        '<div><dt>Source</dt><dd>' + escapeHtml(record.source_short || 'Not recorded') + '</dd></div>' +
      '</dl>' +
      '<a class="inspect" href="' + pageUrl('document.html', { id: record.id }) + '">Inspect the record →</a>' +
    '</article>'
  );
}

function rememberResults(ids) {
  sessionStorage.setItem('lostLibraryResults', JSON.stringify(ids));
  sessionStorage.setItem('lostLibraryReturn', window.location.pathname.slice(1) + window.location.search);
}

async function runSearch(state) {
  queryInput.value = state.q;
  sortSelect.value = state.sort;
  collectionSelect.value = state.collection;
  if (collectionSelect.value !== state.collection) {
    collectionSelect.value = 'all';
    showMessage('No such shelf', 'That collection does not exist. Choose one from the Collection menu.');
    return;
  }

  if (state.q === '' && state.collection === 'all') {
    showEmptyShelf();
    return;
  }

  showLoading();

  if (state.q === '') {
    const answer = await getJson(pageUrl('/api/browse', { collection: state.collection }));
    if (!answer.ok) return showMessage('The archive did not answer', answer.message);
    let records = answer.data;
    if (state.sort === 'filename') records.sort((a, b) => a.filename.localeCompare(b.filename));
    if (state.sort === 'date') records.sort((a, b) => (a.date || '9999').localeCompare(b.date || '9999'));
    queryLine.textContent = 'BROWSING SHELF > ' + collectionSelect.options[collectionSelect.selectedIndex].text;
    animateCounter(records.length, 'records on this shelf');
    if (records.length === 0) return showMessage('This shelf is empty', 'No records have been deposited in this collection yet.');
    resultsBox.innerHTML = records.map((record, i) => browseCard(record, i + 1)).join('');
    rememberResults(records.map((record) => record.id));
    return;
  }

  const answer = await getJson(pageUrl('/api/search', state));
  queryLine.textContent = 'QUERY > "' + state.q + '"' +
    (state.collection !== 'all' ? '  IN ' + collectionSelect.options[collectionSelect.selectedIndex].text : '');

  if (!answer.ok) {
    resultCounter.textContent = '';
    return showMessage('That search could not be run', answer.message);
  }
  const data = answer.data;
  if (data.total === 0) {
    resultCounter.textContent = '0 records found';
    return showMessage('Nothing on these shelves', data.message);
  }

  const shownNote = data.total > data.results.length ? ' (showing the first ' + data.results.length + ')' : '';
  animateCounter(data.total, 'records found' + shownNote);
  resultsBox.innerHTML = data.results.map((result, i) => resultCard(result, data.highlight, i + 1)).join('');
  rememberResults(data.results.map((result) => result.id));
}

async function fillCollectionMenu() {
  const answer = await getJson('/api/collections');
  if (!answer.ok) return;
  for (const shelf of answer.data) {
    const option = document.createElement('option');
    option.value = shelf.key;
    option.textContent = shelf.name + ' (' + shelf.count + ')';
    collectionSelect.appendChild(option);
  }
}

searchForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const state = currentState();
  if (state.q === '' && state.collection === 'all') {
    queryLine.textContent = '';
    resultCounter.textContent = '';
    showMessage('Type something first', 'Enter a word or phrase, for example: orkut');
    queryInput.focus();
    return;
  }
  writeAddress(state);
  runSearch(state);
});

for (const select of [sortSelect, collectionSelect]) {
  select.addEventListener('change', () => {
    const state = currentState();
    writeAddress(state);
    runSearch(state);
  });
}

window.addEventListener('popstate', () => runSearch(readAddress()));

async function start() {
  await loadArchiveStatus();
  await fillCollectionMenu();
  runSearch(readAddress());
}

start();
