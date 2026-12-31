"""Rebuild the checked-in 66-book edition from the two eBible snapshots."""
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

BOOKS = """GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV""".split()
EMPTY = [(42,17,36), (44,8,37), (44,15,34), (44,24,7), (45,16,25)]
SOURCE = "https://ebible.org/Scriptures/engwebu_vpl.zip"
TITLE = "World English Bible Updated"

def archive(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected snapshot. Review publisher changes before updating pins.")
    return ZipFile(path)

def reference_map(usfm):
    refs, names, lengths = [], [], []
    for number, code in enumerate(BOOKS, 1):
        name, = [p for p in usfm.namelist() if p.endswith("-"+code+"engwebu.usfm")]
        raw = usfm.read(name).decode("utf-8-sig")
        names.append(re.search(r"(?m)^\\toc2 (.+)", raw)[1].strip())
        counts = []
        for marker, value in re.findall(r"(?m)^\\([cv]) (\S+)", raw):
            if marker == "c":
                if int(value) != len(counts)+1:
                    raise ValueError((code, value))
                counts.append(0)
            else:
                counts[-1] += 1
                if int(value) != counts[-1]:
                    raise ValueError((code, len(counts), value))
                refs.append((number, len(counts), int(value)))
        if not counts or not all(counts):
            raise ValueError(code)
        lengths.append(counts)
    return refs, names, lengths

def validate(edition, lengths):
    if len(lengths) != 66 or sum(map(len, lengths)) != 1189:
        raise ValueError("Invalid chapter map")
    expected = ((b,c,v) for b,book in enumerate(lengths,1)
                for c,n in enumerate(book,1) for v in range(1,n+1))
    for ref, row in zip(expected, edition["verses"], strict=True):
        actual = row["book"], row["chapter"], row["verse"]
        if ref != actual or (ref in EMPTY and row["text"] != "") or (
                ref not in EMPTY and not row["text"].strip()):
            raise ValueError(f"Expected {ref}, found {actual} or invalid text")

def dump(path, obj):
    Path(path).write_bytes((json.dumps(obj, ensure_ascii=False, separators=(",",":"))+"\n").encode())

def build(vpl, usfm):
    with archive(usfm, "fed2d450e61f0deeb22cd003042b3aa9b27ee0864b461f2b493eb7afaf017064") as z:
        refs, names, lengths = reference_map(z)
    with archive(vpl, "5efe75ab4c72f3888890ed20c49c21b7a378d7ebe2a3a020c346e874581e42d2") as z:
        root = ET.fromstring(z.read("engwebu_vpl.xml"))
    verses = [dict(book=BOOKS.index(x.get("b"))+1, chapter=int(x.get("c")),
                   verse=int(x.get("v")), text=(x.text or "").strip())
              for x in root if x.get("b") in BOOKS]
    if refs != [(v["book"],v["chapter"],v["verse"]) for v in verses]:
        raise ValueError("USFM and VPL reference sequences differ")
    edition = dict(translation=TITLE, source=SOURCE, verses=verses)
    validate(edition, lengths)
    dump("data/webu.json", edition)
    dump("data/books.json", dict(names=names, lengths=lengths))
    print(len(refs), names)

if __name__ == "__main__":
    build(*sys.argv[1:])

def native_map(lengths):
    rows = ["        " + ",".join(map(str, book)) + ",0," for book in lengths]
    rows[0] = rows[0].replace(",", "u64,", 1)
    return ("// USFM chapter lengths. Zero ends a book.\n"
            "priv fn webu_sizes() -> Vec<u64> {\n    [\n" +
            "\n".join(rows) + "\n    ].to_vec()\n}\n")
