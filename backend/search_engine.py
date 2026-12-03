import math
import os
import random
import re

from preprocessing import STOP_WORDS, tokenize

MAX_FILE_SIZE = 10 * 1024 * 1024
PHRASE_BONUS = 10
SNIPPET_BEFORE = 90
SNIPPET_AFTER = 220
MAX_QUERY_WORDS = 20
MAX_RESULTS = 50

COLLECTIONS = {
    "tv-and-cartoons": "TV & Cartoons",
    "computer-lab": "Computer Lab",
    "orkut-era": "The Orkut Era",
    "phones-and-gadgets": "Phones & Gadgets",
    "comics-books-and-toys": "Comics, Books & Toys",
    "poems-and-rhymes": "Poems & Rhymes",
    "uncatalogued": "Uncatalogued",
}

COLLECTION_NOTES = {
    "tv-and-cartoons": "Pogo and Hungama after school: Chhota Bheem, Doraemon, Shin-chan, Ben 10 and more.",
    "computer-lab": "The games we played when the teacher wasn't looking: Miniclip, Poptropica, Club Penguin.",
    "orkut-era": "Scraps and testimonials, Yahoo! and Google Talk chats, blogs, cybercafés and FarmVille.",
    "phones-and-gadgets": "Snake on the Nokia, then Temple Run and Subway Surfers on the first smartphones.",
    "comics-books-and-toys": "Tinkle and Amar Chitra Katha on the bookshelf, Beyblades in the school corridor.",
    "poems-and-rhymes": "Humpty Dumpty in playschool, then Daffodils, The Road Not Taken and If— in the English textbook.",
    "uncatalogued": "Files found loose in the archive folder.",
}

ARCHIVE = {
    "folder": "",
    "documents": [],
    "by_id": {},
    "index": {},
    "report": [],
    "error": "",
    "searches": 0,
}

def read_text_file(path):
    try:
        if os.path.getsize(path) > MAX_FILE_SIZE:
            return "", "Too large (over 10 MB)"
        with open(path, "r", encoding="utf-8") as file:
            text = file.read()
    except FileNotFoundError:
        return "", "File went missing while reading"
    except PermissionError:
        return "", "No permission to open this file"
    except UnicodeDecodeError:
        return "", "Unreadable: not valid text (damaged or not really a .txt)"
    except OSError:
        return "", "Could not be opened"

    if "\x00" in text:
        return "", "Unreadable: contains binary data"
    return text, ""

def parse_document(raw_text, filename):
    metadata = {"title": "", "author": "", "translator": "", "date": "",
                "description": "", "source": ""}
    body = raw_text

    if "\n---\n" in raw_text:
        header, body = raw_text.split("\n---\n", 1)
        for line in header.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower()
                if key in metadata:
                    metadata[key] = value.strip()

    if metadata["title"] == "":
        metadata["title"] = filename[:-4]
    return metadata, body.strip()

def year_of(date):
    match = re.search(r"\d{4}", date)
    if match:
        return int(match.group())
    return 9999

def collection_of(relative_path):
    parts = relative_path.replace("\\", "/").split("/")
    if len(parts) > 1 and parts[0] in COLLECTIONS:
        return parts[0]
    return "uncatalogued"

def read_archive(folder):
    documents = []
    report = []
    seen_texts = {}

    for current_folder, subfolders, filenames in os.walk(folder):
        subfolders.sort()
        for filename in sorted(filenames):
            if filename.startswith("."):
                continue
            path = os.path.join(current_folder, filename)
            relative_path = os.path.relpath(path, folder).replace("\\", "/")
            entry = {"file": relative_path, "status": "indexed", "message": ""}
            report.append(entry)

            if not filename.lower().endswith(".txt"):
                entry["status"] = "skipped"
                entry["message"] = "Not a .txt file"
                continue

            raw_text, problem = read_text_file(path)
            if problem:
                entry["status"] = "unreadable"
                entry["message"] = problem
                continue
            if raw_text.strip() == "":
                entry["status"] = "empty"
                entry["message"] = "Empty file"
                continue

            metadata, body = parse_document(raw_text, filename)
            if len(tokenize(body)) == 0:
                entry["status"] = "empty"
                entry["message"] = "No words in this file (only symbols)"
                continue
            if body in seen_texts:
                entry["status"] = "duplicate"
                entry["message"] = "Same text as " + seen_texts[body] + " — not indexed twice"
                continue
            seen_texts[body] = relative_path

            documents.append({
                "id": len(documents) + 1,
                "filename": filename,
                "path": relative_path,
                "collection": collection_of(relative_path),
                "title": metadata["title"],
                "author": metadata["author"],
                "date": metadata["date"],
                "year": year_of(metadata["date"]),
                "description": metadata["description"],
                "translator": metadata["translator"],
                "source": metadata["source"],
                "text": body,
                "size": os.path.getsize(path),
                "modified": os.path.getmtime(path),
            })

    return documents, report

def build_index(documents):
    index = {}
    for doc in documents:
        words = tokenize(doc["title"] + " " + doc["author"] + " " + doc["text"])
        doc["words"] = words
        doc["total_words"] = len(words)

        counts = {}
        for word in words:
            counts[word] = counts.get(word, 0) + 1
        doc["counts"] = counts

        for word, count in counts.items():
            if word not in index:
                index[word] = {}
            index[word][doc["id"]] = count
    return index

def load_archive(folder):
    ARCHIVE["folder"] = folder
    ARCHIVE["error"] = ""
    if not os.path.isdir(folder):
        ARCHIVE["documents"], ARCHIVE["report"], ARCHIVE["index"], ARCHIVE["by_id"] = [], [], {}, {}
        ARCHIVE["error"] = "The archive folder is missing: " + folder
        return

    documents, report = read_archive(folder)
    ARCHIVE["documents"] = documents
    ARCHIVE["report"] = report
    ARCHIVE["index"] = build_index(documents)
    ARCHIVE["by_id"] = {doc["id"]: doc for doc in documents}

def term_frequency(doc, word):
    return doc["counts"].get(word, 0) / doc["total_words"] * 1000

def inverse_document_frequency(word):
    total_docs = len(ARCHIVE["documents"])
    docs_with_word = len(ARCHIVE["index"].get(word, {}))
    if docs_with_word == 0:
        return 0
    return 1 + math.log(total_docs / docs_with_word)

def contains_phrase(words, phrase):
    width = len(phrase)
    for start in range(len(words) - width + 1):
        if words[start:start + width] == phrase:
            return True
    return False

def process_query(query):
    if query is None or query.strip() == "":
        return [], "Type a word or phrase to search the archive."
    words = tokenize(query)
    if len(words) == 0:
        return [], "Your search only has symbols. Try letters or numbers."
    if len(words) > MAX_QUERY_WORDS:
        return [], "Please use at most " + str(MAX_QUERY_WORDS) + " words."
    return words, ""

def find_whole_word(lower_text, word, start=0):
    position = lower_text.find(word, start)
    while position != -1:
        before = lower_text[position - 1] if position > 0 else " "
        end = position + len(word)
        if end < len(lower_text) and lower_text[end] == "s":
            end += 1
        after = lower_text[end] if end < len(lower_text) else " "
        if not before.isalnum() and not after.isalnum():
            return position
        position = lower_text.find(word, position + 1)
    return -1

def find_phrase(lower_text, phrase):
    position = find_whole_word(lower_text, phrase[0])
    while position != -1:
        following = tokenize(lower_text[position:position + 30 * len(phrase)])
        if following[:len(phrase)] == phrase:
            return position
        position = find_whole_word(lower_text, phrase[0], position + 1)
    return -1

def make_snippet(text, words, phrase):
    lower_text = text.lower()
    position = -1
    if phrase:
        position = find_phrase(lower_text, phrase)

    useful = sorted(words, key=inverse_document_frequency, reverse=True)
    for word in useful:
        if position != -1:
            break
        position = find_whole_word(lower_text, word)
    if position == -1:
        position = 0

    start = max(0, position - SNIPPET_BEFORE)
    end = min(len(text), position + SNIPPET_AFTER)
    while start > 0 and text[start - 1].isalnum():
        start += 1
    while end < len(text) and text[end].isalnum():
        end += 1

    snippet = " ".join(text[start:end].split())
    if start > 0:
        snippet = "… " + snippet
    if end < len(text):
        snippet = snippet + " …"
    return snippet

def sort_results(results, sort_by):
    if sort_by == "filename":
        results.sort(key=lambda r: r["filename"].lower())
    elif sort_by == "occurrences":
        results.sort(key=lambda r: r["occurrences"], reverse=True)
    elif sort_by == "date":
        results.sort(key=lambda r: r["year"])
    return results

def search(query, collection="all", sort_by="relevance"):
    words, problem = process_query(query)
    answer = {"query": query or "", "words": words, "highlight": [], "total": 0, "results": [], "message": problem}
    if problem:
        return answer

    ARCHIVE["searches"] += 1
    unique_words = list(dict.fromkeys(words))
    scoring_words = [w for w in unique_words if w not in STOP_WORDS]
    if len(scoring_words) == 0:
        scoring_words = unique_words
    answer["highlight"] = scoring_words
    scores = {}

    for word in scoring_words:
        postings = ARCHIVE["index"].get(word, {})
        idf = inverse_document_frequency(word)
        for doc_id in postings:
            doc = ARCHIVE["by_id"][doc_id]
            if collection != "all" and doc["collection"] != collection:
                continue
            scores[doc_id] = scores.get(doc_id, 0) + term_frequency(doc, word) * idf

    results = []
    for doc_id, score in scores.items():
        doc = ARCHIVE["by_id"][doc_id]
        phrase_found = len(words) > 1 and contains_phrase(doc["words"], words)
        if phrase_found:
            score += PHRASE_BONUS
        results.append({
            "id": doc_id,
            "title": doc["title"],
            "filename": doc["filename"],
            "collection": doc["collection"],
            "collection_name": COLLECTIONS[doc["collection"]],
            "date": doc["date"],
            "year": doc["year"],
            "author": doc["author"],
            "description": doc["description"],
            "source_short": short_source(doc["source"]),
            "score": round(score, 2),
            "occurrences": sum(doc["counts"].get(w, 0) for w in scoring_words),
            "phrase": phrase_found,
            "doc": doc,
        })

    results.sort(key=lambda r: r["score"], reverse=True)
    for rank, result in enumerate(results, start=1):
        result["rank"] = rank

    sort_results(results, sort_by)
    shown = results[:MAX_RESULTS]
    for result in shown:
        phrase = words if result["phrase"] else []
        result["snippet"] = make_snippet(result["doc"]["text"], scoring_words, phrase)
    for result in results:
        del result["doc"]

    answer["total"] = len(results)
    answer["results"] = shown
    if len(results) == 0:
        answer["message"] = "No record in this archive mentions that. Try another word."
    return answer

def short_source(source):
    for separator in [" (", " — ", ", http"]:
        if separator in source:
            source = source.split(separator)[0]
    return source

def card_for(doc):
    return {
        "id": doc["id"], "title": doc["title"], "filename": doc["filename"],
        "path": doc["path"], "collection": doc["collection"],
        "collection_name": COLLECTIONS[doc["collection"]],
        "author": doc["author"], "translator": doc["translator"], "date": doc["date"],
        "description": doc["description"], "source": doc["source"],
        "source_short": short_source(doc["source"]),
        "words": doc["total_words"], "size": doc["size"],
    }

def get_document(doc_id):
    doc = ARCHIVE["by_id"].get(doc_id)
    if doc is None:
        return None
    full = card_for(doc)
    full["text"] = doc["text"]
    return full

def collections_summary():
    summary = []
    for key, name in COLLECTIONS.items():
        docs = [d for d in ARCHIVE["documents"] if d["collection"] == key]
        if key == "uncatalogued" and len(docs) == 0:
            continue
        summary.append({
            "key": key, "name": name, "note": COLLECTION_NOTES[key], "count": len(docs),
            "words": sum(d["total_words"] for d in docs),
            "examples": [card_for(d) for d in docs[:3]],
        })
    summary.sort(key=lambda shelf: shelf["count"] == 0)
    return summary

def browse(collection):
    docs = [card_for(d) for d in ARCHIVE["documents"]
            if collection == "all" or d["collection"] == collection]
    return docs

def random_document():
    if len(ARCHIVE["documents"]) == 0:
        return None
    return random.choice(ARCHIVE["documents"])["id"]

def recent_documents(how_many=4):
    newest = sorted(ARCHIVE["documents"], key=lambda d: d["modified"], reverse=True)
    picked = []
    shelves_used = set()
    for doc in newest:
        if doc["collection"] not in shelves_used:
            picked.append(card_for(doc))
            shelves_used.add(doc["collection"])
        if len(picked) == how_many:
            break
    return picked

def status():
    counts = {}
    for entry in ARCHIVE["report"]:
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
    return {
        "error": ARCHIVE["error"],
        "documents": len(ARCHIVE["documents"]),
        "words": sum(d["total_words"] for d in ARCHIVE["documents"]),
        "distinct_words": len(ARCHIVE["index"]),
        "files_seen": len(ARCHIVE["report"]),
        "searches": ARCHIVE["searches"],
        "counts": counts,
        "problems": [e for e in ARCHIVE["report"] if e["status"] != "indexed"],
    }
