"""Build a standalone HTML reader using only the checked-in public edition."""
import json
from pathlib import Path
from import_webu import validate

books = json.loads(Path("data/books.json").read_bytes())
edition = json.loads(Path("data/webu.json").read_bytes())
validate(edition, books["lengths"])
payload = json.dumps([books["names"], edition["verses"]],ensure_ascii=False).replace("<",r"\u003c")
html = Path("reader.html.in").read_text(encoding="utf8").replace("/*DATA*/",payload)
Path("Blood-Bible.html").write_text(html,encoding="utf8")
