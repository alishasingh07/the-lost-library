# THE LOST LIBRARY

A searchable archive of a 2000s childhood: the cartoons on Pogo and Hungama, the games in the
school computer lab, Orkut scraps, Snake on a Nokia, Tinkle and Beyblades. Type a word or phrase
and the library finds which records talk about it most, lists them from most to least relevant,
and shows a short preview of the matching text. Empty, damaged and non-text files are reported,
and the program never crashes because of them.

- **Backend:** Python 3, standard library only (`http.server`, `json`, `os`, `math`, `random`, `re`; `urllib` in the Wikipedia tool)
- **Frontend:** HTML, CSS, vanilla JavaScript
- No frameworks, no database, no AI APIs. Every result comes from the real `.txt` files in `archive/`.

---

## How to run it

1. Check that Python 3 is installed: `python3 --version`. On Windows the command is `python`.
2. Open a terminal **inside the `the-lost-library` folder**. In VS Code: *File → Open Folder*, then *Terminal → New Terminal*.
3. Start the server:
   ```bash
   python3 backend/server.py
   ```
   The terminal prints a catalogue report:
   ```
   Indexed 62 documents (… words, … distinct words) from 67 files.
      - blank-catalogue-card.txt: empty — Empty file
      - water-damaged-record.txt: unreadable — Unreadable: not valid text …
   ```
4. **Once, before the first demo:** fill the 2000s shelves from Wikipedia. Open a second terminal in the same folder; you need an internet connection.
   ```bash
   python3 tools/fetch_wikipedia.py
   ```
   It prints `saved` or `FAILED` for each article. Then press **Re-catalogue the archive** on the home page, or restart the server.
5. Open **http://localhost:8000** in a browser. Type it in; don't double-click `index.html`.
6. Keep the terminal open while you use the site. Press `Ctrl + C` to stop the server.

If you open `index.html` by double-clicking, the page says "The archive is closed" and explains
how to start the server.

---

## Acquisitions ledger

### Where the records come from
The websites, shows, games and toys are copyrighted, so their own pages are **not** copied.
The archive keeps **Wikipedia's articles about them**. Wikipedia text may be reused under the
Creative Commons Attribution-ShareAlike 4.0 licence, with credit. Every record's catalogue card
names the article, its exact revision link, the date it was retrieved, and the licence.
`tools/fetch_wikipedia.py` downloads them. Run it on your own computer; it needs internet.

### Integrated and indexed (24 Wikipedia records + 16 poems)

| Shelf (folder) | Records |
|---|---|
| **TV & Cartoons** (`archive/tv-and-cartoons/`) | Chhota Bheem · Doraemon · Crayon Shin-chan · Ben 10 · Pogo (TV channel) · Hungama TV |
| **Computer Lab** (`archive/computer-lab/`) | Miniclip · Club Penguin · Poptropica · Neopets |
| **The Orkut Era** (`archive/orkut-era/`) | Orkut · Yahoo! Messenger · Google Talk · Blogger · Rediff.com · Internet café · FarmVille |
| **Phones & Gadgets** (`archive/phones-and-gadgets/`) | Nokia 1100 · Snake (video game genre) · Temple Run · Subway Surfers |
| **Comics, Books & Toys** (`archive/comics-books-and-toys/`) | Tinkle · Amar Chitra Katha · Beyblade |

### Poems & Rhymes (`archive/poems-and-rhymes/`, 16 records)
Nursery rhymes and school-textbook poems, copied line for line by a script out of Project Gutenberg
books. They were not typed from memory. All were first published before 1929, so they are in the public domain.

| Poem | Source |
|---|---|
| Rain, Rain, Go Away · Jack Be Nimble · Hickory, Dickory, Dock · Humpty Dumpty · Jack and Jill · Baa, Baa, Black Sheep · Little Bo-Peep · Three Blind Mice · London Bridge · Pussy-Cat, Pussy-Cat | *The Real Mother Goose* (1916), Gutenberg #10607 |
| Trees: Joyce Kilmer | *Trees and Other Poems* (1914), #263 |
| I Wandered Lonely as a Cloud (Daffodils): Wordsworth | *Poems in Two Volumes* (1807), #8824. This is the first printed version; the later version adds a stanza |
| The Road Not Taken: Robert Frost | *Mountain Interval* (1916), #29345 |
| If—: Rudyard Kipling | *Rewards and Fairies* (1910), #556 |
| The Owl and the Pussy-Cat: Edward Lear | *Nonsense Songs* (1871; 1894 edition), #13647 |
| Where the Mind is Without Fear: Rabindranath Tagore | *Gitanjali*, #7164 |

Not included:
- *Twinkle, Twinkle, Little Star* is not in *The Real Mother Goose*.
- *Stopping by Woods on a Snowy Evening* could not be downloaded from a source this build could reach.
- Hindi poems (such as *Jhansi ki Rani*) are not included, because the search engine only reads English letters for now.

### Waiting for one more run of the script

Running `python3 tools/fetch_wikipedia.py` again adds these. Articles already saved are skipped.

- TV & Cartoons: Oggy and the Cockroaches, Pokémon (TV series), Shaktimaan, Phineas and Ferb, Hannah Montana
- Computer Lab: Microsoft Paint, 3D Pinball for Windows – Space Cadet, Road Rash, Microsoft Encarta
- The Orkut Era: Windows Live Messenger
- Phones & Gadgets: Nokia 3310, Angry Birds, Fruit Ninja
- Comics, Books & Toys: Chacha Chaudhary, Champak, Harry Potter, Diary of a Wimpy Kid, Geronimo Stilton

### Unavailable
- **Friv:** the download failed on every try. Wikipedia probably has no article with that exact title. It is left out rather than replaced with something invented.
- **The sites' own pages** (Friv games, Orkut profiles, old blogs): copyrighted, and many no longer exist.

### Removed in this version
The older material (Tagore, Kipling, Gandhi, folk tales, the Constitution) was moved out of
`archive/` so the library is about the 2000s only. On the build computer it was kept in
`_removed-old-archive/`, outside the archive.

### Add your own memories
The most original records are the ones only you can write. For example, save
`archive/orkut-era/my-first-orkut-scrap.txt` with `Author:` set to your name, then press
**Re-catalogue the archive**.

```
Title: My first Orkut scrap
Author: (your name)
Date: (year, if you remember it)
Description: A memory of my first Orkut account.
Source: Personal memory, written for The Lost Library
---
(write the memory here)
```

---

## How it meets the brief

| Requirement | Where it happens |
|---|---|
| Reads and indexes multiple `.txt` files | `read_archive()` and `build_index()` in `backend/search_engine.py` |
| Lowercasing, punctuation removal, tokenising | `clean_text()` and `tokenize()` in `backend/preprocessing.py` |
| Inverted index | `build_index()`: `word → {document id: count}` |
| Word and phrase queries | `process_query()`, `search()`, and `contains_phrase()` (sliding window) |
| Ranking by relevance (TF-IDF) | `term_frequency()`, `inverse_document_frequency()` and `search()` |
| Most relevant first, previews, highlighting | `search()` and `make_snippet()`, plus `highlightWords()` in `js/common.js` |
| Read the complete document | `document.html` with `/api/document` |
| Empty / unreadable files, missing folder | `read_text_file()`, `read_archive()` and `load_archive()`; shown in the home-page Condition Report |
| Sorting and collection filter | `sort_results()`; the `collection` parameter of `search()` |
| Random Memory | `random_document()` with `/api/random`; the "✦ Random Memory" button on the home and search pages |
| Metadata: title, author, date, collection, source, description | the catalogue-card header of each file, read by `parse_document()`. Missing fields show as "Undated" or "Not recorded" and are never guessed |

---

## The code, file by file

### `backend/preprocessing.py`: turning text into words
- `clean_text(text)`: lowercases the text and replaces every character that isn't a–z or 0–9 with a space.
- `stem(word)`: a tiny stemmer that drops a plural "s" ("scraps" → "scrap"). The same rule is in `js/common.js`, so highlighting matches.
- `tokenize(text)`: `clean_text`, then `split()`, then `stem` on each word.
- `STOP_WORDS`: common words like *the* and *of*. They are left out of the score but still count for the exact-phrase check.

### `backend/search_engine.py`: the search engine
**Reading**
- `read_text_file(path)`: opens one file and returns `(text, problem)`. It never crashes: missing file, no permission, invalid bytes, binary data and files over 10 MB each get a message.
- `parse_document(raw, filename)`: splits the catalogue-card header (`Title:`, `Date:` …) from the body text.
- `year_of(date)`: the first 4-digit year in a date, used for sorting.
- `collection_of(path)`: the first folder name, for example `childhood/…` gives `childhood`.
- `read_archive(folder)`: walks the folder and returns readable documents plus a report entry for every file. Exact duplicates are found with a dictionary keyed by the text (hashing).

**Indexing**
- `build_index(documents)`: builds the inverted index and stores each document's word list, word counts and length.
- `load_archive(folder)`: runs it all. A missing archive folder is reported, not crashed on.

**Scoring**
- `term_frequency(doc, word)`: how many times the word appears per 1,000 words of the document.
- `inverse_document_frequency(word)`: `1 + log(total documents / documents containing the word)`. Rarer words score higher.
- `contains_phrase(words, phrase)`: a sliding window that checks whether the words appear side by side.

**Searching**
- `process_query(query)`: cleans the query and rejects empty queries, symbols-only queries and queries over 20 words.
- `search(query, collection, sort_by)`: scores every document listed under the query words: Σ TF × IDF, plus 10 for the exact phrase. It ranks them, makes previews and returns a dictionary.
- `find_whole_word()`, `find_phrase()`, `make_snippet()`: find the best place for the preview, centred on the exact phrase or else the rarest query word.
- `sort_results()`: sorts by relevance, occurrences, filename or date.

**Feeding the pages**
- `get_document(id)`, `collections_summary()`, `browse()`, `recent_documents()`, `random_document()`, `status()`.

### `backend/server.py`: connecting pages to Python
`ThreadingHTTPServer` handles each browser connection separately. `LibraryHandler` serves the HTML, CSS and JS files. It answers `/api/...` addresses with JSON:

| Address | Answer |
|---|---|
| `GET /api/search?q=…&sort=…&collection=…` | ranked results |
| `GET /api/document?id=…` | one full record |
| `GET /api/random` | `{ "id": … }` of a random record |
| `GET /api/collections` · `/api/browse` · `/api/recent` · `/api/status` | shelves, browsing, recent records, status |
| `POST /api/reindex` | read the archive folder again |

### Frontend
- `index.html` + `js/main.js`: home page.
  - Typewriter headline, search bar and Random Memory.
  - Catalogue card and Condition Report (the files that couldn't be read).
  - Recently added, collections, and About.
- `search.html` + `js/search.js`: the research terminal.
  - Sends the query to `/api/search` and draws catalogue-card results.
  - Sort and collection drop-downs.
  - Loading, empty-shelf and error states.
  - The address bar keeps the search, so Back works.
- `document.html` + `js/document.js`: the reading room.
  - The full text with search words highlighted, and the metadata.
  - Previous/next record, and return to results.
- `js/common.js`: shared helpers.
  - `escapeHtml()` makes text safe; `highlightWords()` escapes first, then adds `<mark>`.
  - `getJson()` talks to the server and turns errors into messages.
  - It also runs the Random Memory button.
- `css/style.css`: the look, in 12 numbered sections.

---

## Things to try in the demo
- `two roads diverged`: The Road Not Taken, with the "exact phrase" badge.
- `humpty dumpty`, `daffodils`, `where the mind is without fear`.
- `temple run`: Temple Run first, with the "exact phrase" badge.
- `scrap`: finds Orkut. The small stemmer treats "scraps" and "scrap" as the same word.
- `chhota bheem`, `snake`, `nokia`, `doraemon`.
- `game`, then sort by **Occurrences**, then filter to **Computer Lab**.
- **✦ Random Memory** opens a random record.
- `!!!`, an empty search, and `zzqqxx`: each shows its own message.
- The **Condition Report** on the home page lists the 5 untidy files that were caught.
- Stop the server and reload: "The archive is closed".

**Known limitation:** the stemmer only handles a plain "s" plural ("scraps" → "scrap").
Words like "played" and "playing" are still different words.

---

## Automated tests

Run `python3 tests.py` from the project folder. Seventeen checks run in under a second:
text cleaning and plurals; the empty, symbols-only, damaged, non-.txt and duplicate files
being reported; a missing archive folder not crashing; the most relevant record ranking
first; the exact-phrase bonus; results in score order; previews present; empty, symbols-only
and unknown queries; sorting by filename; and the collection filter.
