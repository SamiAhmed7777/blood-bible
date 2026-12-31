# Blood Bible

Read, navigate and search all 66 books of the World English Bible Updated offline.
The included publisher text needs no account or external service.

## Read offline

Run `python make_reader.py` with Python 3.10+ from this directory, then open
`Blood-Bible.html` in a browser. That single file works on its own. Choose a
book and chapter, move across chapters with the arrows, or enter a full name
such as `John 14:16–21`, `1 John 1:1`, or `Psalms 119`. Text searches show
the first 200 matches with links back to the chapter. The HTML reader uses
JavaScript and the same public data as the native library.

## Blood API

Pass the UTF-8 contents of data/webu.json to `load_webu(data)?`. This checks
the edition identity, exact chapter and verse sequence, and empty positions.
`load_json` also performs those checks for the bundled identity. Other editions
retain the original structural validation, including support for partial data.

- `books(e)` and `chapters(e,43)?` list available numbers in order.
- `chapter(e,43,14)?` returns John 14. `lookup(e,43,14,16)?` returns one row.
- `passage(e,43,14,16,21)?` returns an inclusive range within a chapter.
- `search(e,"peace",20)?` uses ASCII case folding with a maximum of 200 results.

Use only separately authorized NASB 1995 JSON with `load_json`. Supply your own
translation and source strings and an ordered verses array with numeric book,
chapter and verse and nonempty text. Keep licensed files outside the repository.
No NASB text is bundled. The reader generator is for the bundled WEBU only.

## Provenance and verification

[eBible.org](https://ebible.org/details.php?id=engwebu) snapshot dated
25 December 2026, filtered to the 39 OT and 27 NT books by USFM code.
The [publisher permits redistribution](https://ebible.org/engwebu/copyright.htm)
of this public-domain text. World English Bible is an eBible.org trademark.
Use another name for changed wording. Software is MIT licensed separately.

The VPL XML contains verse text without footnotes or headings. Only surrounding
whitespace is stripped. Independent USFM markers give 1,189 chapters and
31,103 numbered positions, including 31,098 with text. Luke 17:36, Acts 8:37,
15:34, 24:7 and Romans 16:25 have notes only. Their empty strings preserve the
source numbering. The HTML reader marks these positions separately.
No missing wording is supplied. The native validator checks structure.
The Python tests also check exact file hashes.

To rebuild, obtain [VPL](https://ebible.org/Scriptures/engwebu_vpl.zip) and
[USFM](https://ebible.org/Scriptures/engwebu_usfm.zip). These URLs can change.
The importer refuses other archive hashes. No downloads are needed to test
or read the checked-in files.

```sh
python import_webu.py engwebu_vpl.zip engwebu_usfm.zip
python -m unittest
blood check
blood lint
blood test --engine vm
blood test --engine native
python full_test.py
python full_test.py native
python make_reader.py
python smoke_reader.py
```

Full tests embed the real JSON in a temporary capability-free package. Native
tests require Clang. The optional browser smoke test uses Playwright Chromium.
