import json
import os
import re
import subprocess
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "TheLostLibrary/1.0 (student hackathon project; Python urllib)"
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_FOLDER = os.path.join(PROJECT_FOLDER, "archive")

ARTICLES = [
    ("Chhota Bheem", "tv-and-cartoons", "Chhota Bheem, the Indian animated series."),
    ("Doraemon", "tv-and-cartoons", "Doraemon, the robot cat from the future."),
    ("Crayon Shin-chan", "tv-and-cartoons", "Crayon Shin-chan, the manga and anime."),
    ("Ben 10", "tv-and-cartoons", "Ben 10, the animated series and franchise."),
    ("Pogo (TV channel)", "tv-and-cartoons", "Pogo, the Indian children's TV channel."),
    ("Hungama TV", "tv-and-cartoons", "Hungama TV, the Indian children's TV channel."),
    ("Oggy and the Cockroaches", "tv-and-cartoons", "Oggy and the Cockroaches, the animated series."),
    ("Pokémon (TV series)", "tv-and-cartoons", "The Pokémon anime series."),
    ("Shaktimaan", "tv-and-cartoons", "Shaktimaan, the Indian superhero TV series."),
    ("Phineas and Ferb", "tv-and-cartoons", "Phineas and Ferb, the animated series."),
    ("Hannah Montana", "tv-and-cartoons", "Hannah Montana, the Disney Channel series."),
    ("Friv", "computer-lab", "Friv, the website of free browser games."),
    ("Miniclip", "computer-lab", "Miniclip, the online games website."),
    ("Club Penguin", "computer-lab", "Club Penguin, the online world of penguin avatars."),
    ("Poptropica", "computer-lab", "Poptropica, the island-adventure game website for children."),
    ("Neopets", "computer-lab", "Neopets, the virtual pet website."),
    ("Microsoft Paint", "computer-lab", "Microsoft Paint, the drawing program on every school computer."),
    ("3D Pinball for Windows – Space Cadet", "computer-lab", "Space Cadet, the pinball game that came with Windows."),
    ("Road Rash", "computer-lab", "Road Rash, the motorbike racing game."),
    ("Microsoft Encarta", "computer-lab", "Encarta, the encyclopedia on a CD-ROM."),
    ("Orkut", "orkut-era", "Orkut, Google's social network of scraps and testimonials."),
    ("Yahoo! Messenger", "orkut-era", "Yahoo! Messenger, the instant messaging app."),
    ("Google Talk", "orkut-era", "Google Talk, Google's instant messaging service."),
    ("Windows Live Messenger", "orkut-era", "Windows Live Messenger (MSN), the instant messaging app."),
    ("Blogger (service)", "orkut-era", "Blogger (Blogspot), the blogging platform."),
    ("Rediff.com", "orkut-era", "Rediff.com, the Indian web portal."),
    ("Internet café", "orkut-era", "Internet cafés, where many people first went online."),
    ("FarmVille", "orkut-era", "FarmVille, the farming game on Facebook."),
    ("Nokia 1100", "phones-and-gadgets", "The Nokia 1100 mobile phone."),
    ("Nokia 3310", "phones-and-gadgets", "The Nokia 3310 mobile phone."),
    ("Snake (video game genre)", "phones-and-gadgets", "Snake games, including the version on Nokia phones."),
    ("Temple Run", "phones-and-gadgets", "Temple Run, the endless-running mobile game."),
    ("Subway Surfers", "phones-and-gadgets", "Subway Surfers, the endless-running mobile game."),
    ("Angry Birds (video game)", "phones-and-gadgets", "Angry Birds, the bird-slinging mobile game."),
    ("Fruit Ninja", "phones-and-gadgets", "Fruit Ninja, the fruit-slicing mobile game."),
    ("Tinkle (magazine)", "comics-books-and-toys", "Tinkle, the Indian children's comics magazine."),
    ("Amar Chitra Katha", "comics-books-and-toys", "Amar Chitra Katha, the Indian comic books of myths, legends and history."),
    ("Chacha Chaudhary", "comics-books-and-toys", "Chacha Chaudhary, the Indian comic-strip hero."),
    ("Champak (magazine)", "comics-books-and-toys", "Champak, the Indian children's magazine."),
    ("Beyblade", "comics-books-and-toys", "Beyblade, the spinning-top toys and anime."),
    ("Harry Potter", "comics-books-and-toys", "Harry Potter, the book and film series."),
    ("Diary of a Wimpy Kid", "comics-books-and-toys", "Diary of a Wimpy Kid, the illustrated book series."),
    ("Geronimo Stilton", "comics-books-and-toys", "Geronimo Stilton, the children's book series."),
]

def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.URLError as error:
        if "CERTIFICATE_VERIFY_FAILED" not in str(error):
            raise
        result = subprocess.run(["curl", "--silent", "--fail", "--max-time", "30",
                                 "--user-agent", USER_AGENT, url],
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise OSError("curl could not download it (code " + str(result.returncode) + ")")
        return result.stdout

def fetch_article(title):
    params = {
        "action": "query", "format": "json", "redirects": "1",
        "prop": "extracts|info", "explaintext": "1", "titles": title,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(download(url))

    page = list(data["query"]["pages"].values())[0]
    if "missing" in page:
        raise ValueError("no Wikipedia article with this title")
    text = page.get("extract", "").strip()
    if text == "":
        raise ValueError("the article came back empty")
    return page["title"], text, page.get("lastrevid", "")

def fetch_with_retries(title, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return fetch_article(title)
        except ValueError:
            raise
        except Exception:
            if attempt == attempts:
                raise
            time.sleep(5 * attempt)

def tidy(text):
    text = re.sub(r"^=+\s*(.*?)\s*=+\s*$", r"\1", text, flags=re.M)
    lines = text.strip().split("\n")
    empty_headings = {"References", "External links", "Notes", "Further reading", "See also", "Citations", "Sources", ""}
    while lines and lines[-1].strip() in empty_headings:
        lines.pop()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

def file_name_for(title):
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
    return "wikipedia-" + slug + ".txt"

def save_article(requested_title, real_title, text, revision_id, folder, description):
    link_title = urllib.parse.quote(real_title.replace(" ", "_"))
    source = ("Wikipedia, \"" + real_title + "\", revision " + str(revision_id) + ", "
              "https://en.wikipedia.org/w/index.php?title=" + link_title + "&oldid=" + str(revision_id) +
              " — text available under the Creative Commons Attribution-ShareAlike 4.0 licence")
    card = (
        "Title: " + real_title + "\n"
        "Author: Wikipedia contributors\n"
        "Date: Article text as retrieved on " + date.today().isoformat() + "\n"
        "Description: " + description + "\n"
        "Source: " + source + "\n"
        "---\n"
    )
    os.makedirs(os.path.join(ARCHIVE_FOLDER, folder), exist_ok=True)
    path = os.path.join(ARCHIVE_FOLDER, folder, file_name_for(requested_title))
    with open(path, "w", encoding="utf-8") as file:
        file.write(card + tidy(text) + "\n")
    return path

def main():
    saved, failed = [], []
    for title, folder, description in ARTICLES:
        existing = os.path.join(ARCHIVE_FOLDER, folder, file_name_for(title))
        if os.path.exists(existing):
            saved.append(title)
            print("  have    ", os.path.relpath(existing, PROJECT_FOLDER))
            continue
        try:
            real_title, text, revision_id = fetch_with_retries(title)
            path = save_article(title, real_title, text, revision_id, folder, description)
            saved.append(title)
            print("  saved   ", os.path.relpath(path, PROJECT_FOLDER), f"({len(text.split()):,} words)")
        except Exception as error:
            failed.append(title)
            print("  FAILED  ", title, "->", error)
        time.sleep(1.5)

    print(f"\nSaved {len(saved)} of {len(ARTICLES)} articles.")
    if failed:
        print("Not saved (tell the librarian, or try again later):", ", ".join(failed))
    print("Now restart the server, or press “Re-catalogue the archive” on the home page.")

if __name__ == "__main__":
    main()
