import os
import sys
import unittest

PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT_FOLDER, "backend"))

import search_engine
from preprocessing import tokenize

ARCHIVE_FOLDER = os.path.join(PROJECT_FOLDER, "archive")


def status_of(filename):
    for entry in search_engine.ARCHIVE["report"]:
        if entry["file"] == filename:
            return entry["status"]
    return None


class TestCleaning(unittest.TestCase):

    def test_lowercase_punctuation_and_plurals(self):
        self.assertEqual(tokenize("Orkut SCRAPS!"), ["orkut", "scrap"])

    def test_words_ending_in_ss_are_not_cut(self):
        self.assertEqual(tokenize("class"), ["class"])


class TestUntidyFiles(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        search_engine.load_archive(ARCHIVE_FOLDER)

    def test_empty_file_is_reported(self):
        self.assertEqual(status_of("blank-catalogue-card.txt"), "empty")

    def test_symbols_only_file_is_reported(self):
        self.assertEqual(status_of("smudged-index-card.txt"), "empty")

    def test_damaged_file_does_not_crash(self):
        self.assertEqual(status_of("water-damaged-record.txt"), "unreadable")

    def test_non_text_file_is_skipped(self):
        self.assertEqual(status_of("reading-room-photo.jpg"), "skipped")

    def test_duplicate_is_not_indexed_twice(self):
        self.assertEqual(status_of("orkut-era/wikipedia-orkut_photocopy.txt"), "duplicate")

    def test_missing_folder_does_not_crash(self):
        search_engine.load_archive(os.path.join(PROJECT_FOLDER, "no-such-folder"))
        self.assertIn("missing", search_engine.ARCHIVE["error"])
        search_engine.load_archive(ARCHIVE_FOLDER)


class TestSearch(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        search_engine.load_archive(ARCHIVE_FOLDER)

    def test_most_relevant_document_comes_first(self):
        answer = search_engine.search("temple run")
        self.assertEqual(answer["results"][0]["title"], "Temple Run")

    def test_exact_phrase_gets_the_bonus(self):
        answer = search_engine.search("temple run")
        self.assertTrue(answer["results"][0]["phrase"])

    def test_results_are_in_order_of_score(self):
        scores = [r["score"] for r in search_engine.search("game")["results"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_every_result_has_a_preview(self):
        for result in search_engine.search("nokia")["results"]:
            self.assertNotEqual(result["snippet"], "")

    def test_symbols_only_query_gives_a_message(self):
        answer = search_engine.search("!!!")
        self.assertEqual(answer["total"], 0)
        self.assertNotEqual(answer["message"], "")

    def test_empty_query_gives_a_message(self):
        self.assertNotEqual(search_engine.search("")["message"], "")

    def test_unknown_word_finds_nothing(self):
        self.assertEqual(search_engine.search("zzqqxx")["total"], 0)

    def test_sort_by_filename_is_alphabetical(self):
        names = [r["filename"].lower() for r in search_engine.search("game", sort_by="filename")["results"]]
        self.assertEqual(names, sorted(names))

    def test_collection_filter_keeps_one_shelf(self):
        results = search_engine.search("game", collection="computer-lab")["results"]
        for result in results:
            self.assertEqual(result["collection"], "computer-lab")


if __name__ == "__main__":
    unittest.main(verbosity=2)
