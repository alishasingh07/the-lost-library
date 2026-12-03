'use strict';

const ledger = document.getElementById('ledger');
const conditionList = document.getElementById('conditionList');
const recentList = document.getElementById('recentList');
const collectionList = document.getElementById('collectionList');
const recatalogueBtn = document.getElementById('recatalogueBtn');
const cataloguing = document.getElementById('cataloguing');

const STATUS_NAMES = {
  empty: 'Empty',
  unreadable: 'Unreadable',
  skipped: 'Not a text file',
  duplicate: 'Duplicate',
};

function typeHeadline() {
  const title = document.getElementById('heroTitle');
  const fullText = title.textContent;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  title.textContent = '';
  title.classList.add('typing');
  let i = 0;
  const timer = setInterval(() => {
    title.textContent = fullText.slice(0, i + 1);
    i++;
    if (i >= fullText.length) {
      clearInterval(timer);
      title.classList.remove('typing');
    }
  }, 38);
}

function renderCatalogue(info) {
  if (!info) {
    ledger.innerHTML = '<div><dt>Records catalogued</dt><dd>—</dd></div>';
    conditionList.innerHTML = '<li class="muted">Unavailable while the archive is closed.</li>';
    return;
  }
  if (info.error) {
    ledger.innerHTML = '<div><dt>Status</dt><dd>Missing</dd></div>';
    conditionList.innerHTML = '<li>' + escapeHtml(info.error) + '</li>';
    return;
  }

  ledger.innerHTML =
    '<div><dt>Records catalogued</dt><dd>' + formatNumber(info.documents) + '</dd></div>' +
    '<div><dt>Files examined</dt><dd>' + formatNumber(info.files_seen) + '</dd></div>' +
    '<div><dt>Words indexed</dt><dd>' + formatNumber(info.words) + '</dd></div>' +
    '<div><dt>Distinct terms</dt><dd>' + formatNumber(info.distinct_words) + '</dd></div>';

  if (info.problems.length === 0) {
    conditionList.innerHTML = '<li class="muted">Every file was readable. Nothing to report.</li>';
    return;
  }
  conditionList.innerHTML = info.problems.map((problem) =>
    '<li><span class="tag tag-' + escapeHtml(problem.status) + '">' + escapeHtml(STATUS_NAMES[problem.status] || problem.status) + '</span>' +
    '<span class="mono file-name">' + escapeHtml(problem.file) + '</span>' +
    '<span class="reason">' + escapeHtml(problem.message) + '</span></li>'
  ).join('');
}

async function recatalogue() {
  recatalogueBtn.disabled = true;
  cataloguing.hidden = false;
  try {
    const response = await fetch('/api/reindex', { method: 'POST' });
    await response.json();
  } catch (error) {
    showArchiveClosed();
  }
  await loadPage();
  cataloguing.hidden = true;
  recatalogueBtn.disabled = false;
}

function recordCard(record) {
  return (
    '<a class="mini-card" href="' + pageUrl('document.html', { id: record.id }) + '">' +
      '<span class="mono card-label">' + escapeHtml(record.collection_name) + '</span>' +
      '<span class="mini-title">' + escapeHtml(record.title) + '</span>' +
      '<span class="mono meta">' + escapeHtml(record.filename) + ' · ' + escapeHtml(dateLabel(record)) + '</span>' +
      '<span class="stamp">Archived</span>' +
    '</a>'
  );
}

async function renderRecent() {
  const answer = await getJson('/api/recent');
  if (!answer.ok) {
    recentList.innerHTML = '<p class="muted">Recently added records will appear here once the archive is open.</p>';
    return;
  }
  if (answer.data.length === 0) {
    recentList.innerHTML = '<p class="muted">No records have been added yet.</p>';
    return;
  }
  recentList.innerHTML = answer.data.map(recordCard).join('');
}

async function renderCollections() {
  const answer = await getJson('/api/collections');
  if (!answer.ok) {
    collectionList.innerHTML = '<p class="muted">Collections will appear here once the archive is open.</p>';
    return;
  }

  collectionList.innerHTML = answer.data.map((shelf) => {
    if (shelf.count === 0) {

      return (
        '<article class="collection-card is-empty">' +
          '<p class="mono card-label">Shelf · ' + escapeHtml(shelf.key) + '/</p>' +
          '<h3>' + escapeHtml(shelf.name) + '</h3>' +
          '<p class="muted">' + escapeHtml(shelf.note) + '</p>' +
          '<p class="mono meta">Awaiting acquisition — no documents on this shelf yet.</p>' +
          '<p class="mono meta">To fill it, run <code>python3 tools/fetch_wikipedia.py</code>.</p>' +
        '</article>'
      );
    }
    const examples = shelf.examples.map((d) => '<li>' + escapeHtml(d.title) + '</li>').join('');
    return (
      '<a class="collection-card" href="' + pageUrl('search.html', { collection: shelf.key }) + '">' +
        '<p class="mono card-label">Shelf · ' + escapeHtml(shelf.key) + '/</p>' +
        '<h3>' + escapeHtml(shelf.name) + '</h3>' +
        '<p class="mono meta">' + formatNumber(shelf.count) + ' records · ' + formatNumber(shelf.words) + ' words</p>' +
        '<p class="shelf-note">' + escapeHtml(shelf.note) + '</p>' +
        '<ul class="examples">' + examples + '</ul>' +
        '<span class="browse-link">Browse this shelf →</span>' +
      '</a>'
    );
  }).join('');
}

async function loadPage() {
  const info = await loadArchiveStatus();
  renderCatalogue(info);
  await renderRecent();
  await renderCollections();
}

recatalogueBtn.addEventListener('click', recatalogue);
typeHeadline();
loadPage();
