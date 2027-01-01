#!/usr/bin/env python3
"""Build an exact Blood Bible edition from the publisher's pinned WEBP VPL archive."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

URL = "https://ebible.org/Scriptures/engwebp_vpl.zip"
ARCHIVE_SHA256 = "5f81ef341eb4e8306a33b4a56a56b6439000d7174aceedac5729a9f433ebb868"
SOURCE = "https://ebible.org/bible/details.php?id=engwebp (2026-12-25 VPL)"
BOOKS = "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()
CHAPTERS = (50,40,27,36,34,24,21,4,31,24,22,25,29,36,10,13,10,42,150,31,12,8,66,52,5,48,12,14,3,9,1,4,7,3,3,3,2,14,4,28,16,24,21,28,16,16,13,6,6,4,4,5,3,6,4,3,1,13,5,5,3,5,1,1,1,22)
BLANK = {("LUK",17,36),("ACT",8,37),("ACT",15,34),("ACT",24,7),("ROM",16,25)}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse_xml(xml):
    root = ET.fromstring(xml)
    if root.tag != "verseFile":
        raise ValueError("unexpected root")
    previous = (0,0,0)
    seen_chapters, omitted, verses = set(), set(), []
    for node in root:
        if node.tag != "v" or set(node.attrib) != {"b","c","v"} or len(node):
            raise ValueError("unexpected verse element")
        code = node.attrib["b"]
        book = BOOKS.index(code) + 1
        chapter, verse = int(node.attrib["c"]), int(node.attrib["v"])
        ref = (book,chapter,verse)
        if ref <= previous or not 1 <= chapter <= CHAPTERS[book-1] or not 1 <= verse <= 176:
            raise ValueError(f"invalid/duplicate sequence: {ref}")
        previous = ref
        seen_chapters.add((book,chapter))
        # Remove VPL presentation padding only; preserve the words and punctuation.
        text = (node.text or "").rstrip(" ")
        if not text:
            omitted.add((code,chapter,verse))
            continue
        if len(text.encode("utf-8")) > 4096 or (code,chapter,verse) in BLANK:
            raise ValueError(f"invalid text: {ref}")
        verses.append(dict(book=book,chapter=chapter,verse=verse,text=text))
    expected = {(b,c) for b,n in enumerate(CHAPTERS,1) for c in range(1,n+1)}
    if seen_chapters != expected or omitted != BLANK or len(verses) != 31098 or len(root) != 31103:
        raise ValueError("edition completeness mismatch")
    return dict(translation="World English Bible Updated (WEBP)",source=SOURCE,verses=verses)

def encode(edition):
    return (json.dumps(edition, ensure_ascii=False, separators=(",",":")) + "\n").encode("utf-8")

def book_shards(edition):
    for book in range(1,67):
        yield encode(dict(translation=edition["translation"],source=edition["source"],verses=[v for v in edition["verses"] if v["book"] == book]))

def import_archive(path):
    if path.stat().st_size > 8 * 1024 * 1024 or sha(path.read_bytes()) != ARCHIVE_SHA256:
        raise ValueError("publisher archive does not match pinned SHA-256")
    with zipfile.ZipFile(path) as z:
        info = z.getinfo("engwebp_vpl.xml")
        if info.file_size > 8 * 1024 * 1024:
            raise ValueError("oversized XML")
        edition = parse_xml(z.read(info))
    return encode(edition)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path, help="publisher ZIP (download separately or --download)")
    p.add_argument("output", type=Path, help="generated edition JSON (must not exist)")
    p.add_argument("--download", action="store_true", help="download pinned publisher ZIP to a new file")
    p.add_argument("--books-dir", type=Path, help="also write 66 verified book shards into a new directory")
    args = p.parse_args()
    if args.download:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read(8*1024*1024+1)
        if sha(data) != ARCHIVE_SHA256:
            raise ValueError("publisher archive changed; do not silently repin")
        with args.archive.open("xb") as f:
            f.write(data)
    data = import_archive(args.archive)
    with args.output.open("xb") as f:
        f.write(data)
    if args.books_dir:
        args.books_dir.mkdir()
        for i, shard in enumerate(book_shards(json.loads(data)),1):
            (args.books_dir / f"{i:02d}.json").write_bytes(shard)
    print(f"66 books, 1189 chapters, 31098 non-blank verses, 5 blank source entries omitted; sha256={sha(data)}")

if __name__ == "__main__":
    main()
