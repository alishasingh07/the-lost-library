import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import search_engine

PORT = 8000
BACKEND_FOLDER = os.path.dirname(os.path.abspath(__file__))
PROJECT_FOLDER = os.path.dirname(BACKEND_FOLDER)
ARCHIVE_FOLDER = os.path.join(PROJECT_FOLDER, "archive")

class LibraryHandler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PROJECT_FOLDER, **kwargs)

    def send_json(self, data, status_code=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if not url.path.startswith("/api/"):
            return super().do_GET()

        params = parse_qs(url.query)

        def param(name, default=""):
            return params.get(name, [default])[0]

        try:
            if url.path == "/api/search":
                answer = search_engine.search(param("q"), param("collection", "all"), param("sort", "relevance"))
                self.send_json(answer)

            elif url.path == "/api/document":
                doc_id = param("id")
                if not doc_id.isdigit():
                    return self.send_json({"message": "That record number is not valid."}, 400)
                document = search_engine.get_document(int(doc_id))
                if document is None:
                    return self.send_json({"message": "No record with that number exists in the archive."}, 404)
                self.send_json(document)

            elif url.path == "/api/collections":
                self.send_json(search_engine.collections_summary())

            elif url.path == "/api/browse":
                self.send_json(search_engine.browse(param("collection", "all")))

            elif url.path == "/api/random":
                doc_id = search_engine.random_document()
                if doc_id is None:
                    return self.send_json({"message": "The archive has no records yet."}, 404)
                self.send_json({"id": doc_id})

            elif url.path == "/api/recent":
                self.send_json(search_engine.recent_documents())

            elif url.path == "/api/status":
                self.send_json(search_engine.status())

            else:
                self.send_json({"message": "Unknown address."}, 404)

        except Exception as error:
            print("Error while answering", self.path, "->", error)
            self.send_json({"message": "The archive had a problem answering that request."}, 500)

    def do_POST(self):
        if urlparse(self.path).path == "/api/reindex":
            search_engine.load_archive(ARCHIVE_FOLDER)
            print_report()
            self.send_json(search_engine.status())
        else:
            self.send_json({"message": "Unknown address."}, 404)

    def log_message(self, format, *args):
        if "/api/" in self.path:
            super().log_message(format, *args)

def print_report():
    info = search_engine.status()
    if info["error"]:
        print("!!", info["error"])
        return
    print(f"Indexed {info['documents']} documents ({info['words']:,} words, "
          f"{info['distinct_words']:,} distinct words) from {info['files_seen']} files.")
    for problem in info["problems"]:
        print(f"   - {problem['file']}: {problem['status']} — {problem['message']}")

def main():
    print("Cataloguing the archive in", ARCHIVE_FOLDER, "…")
    search_engine.load_archive(ARCHIVE_FOLDER)
    print_report()

    try:
        server = ThreadingHTTPServer(("localhost", PORT), LibraryHandler)
    except OSError:
        print(f"Port {PORT} is busy. Close the other server (or the other terminal) and try again.")
        sys.exit(1)

    print(f"\nTHE LOST LIBRARY is open at  http://localhost:{PORT}   (Ctrl+C to close)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nLibrary closed.")

if __name__ == "__main__":
    main()
