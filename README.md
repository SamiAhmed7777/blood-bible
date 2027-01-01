# Blood Bible

Scripture reading and search library and experimental terminal reader in native Blood.

## Full public-domain Scripture corpus

The reproducible importer uses the publisher's **World English Bible Updated (WEBP)**, 66-book edition, VPL archive dated 2026-12-25. It checks the archive SHA-256 before parsing, validates canonical order and chapter coverage, and emits 31,098 nonblank verses across 1,189 chapters. Five explicitly empty source entries (Luke 17:36; Acts 8:37, 15:34, 24:7; Romans 16:25) are omitted, not replaced with invented text. VPL trailing presentation spaces are removed; wording and punctuation are retained.

Download and generate locally (Python 3, standard library only):

```sh
python3 tools/import_webp.py webp.zip webp.json --download --books-dir books
```

For offline import from a previously obtained publisher archive, omit `--download`. Output files and book directory must be new. The download is pinned; if the publisher updates the archive the script refuses it pending review. The full JSON is generated locally, not vendored in this repository. Each of the 66 book files is independently SHA-256-pinned in the Blood library.

## Use

Blood 0.0.27 (b574eb11), Clang 16+ for the native terminal entry:

```sh
blood run -- books/43.json 43 chapter 43 14
blood run -- books/43.json 43 verse 43 14 6
blood run -- books/43.json 43 passage 43 14 16 21
blood run -- books/43.json 43 search "love"
blood run -- books/43.json 43 next 43 14
```

The first number selects the pinned book file, and the next number selects the requested canonical book. Search and navigation are limited to the loaded book. Use `webp.json 0` for whole-edition navigation and search; native full-file execution remains unverified. Passage requests fail if a verse is missing; chapter readers display the actual available verse numbers.

## Verify

```sh
blood check
blood lint
blood test --engine vm
python3 tools/verify_webp.py webp.zip --blood blood
```

The last command generates disposable Blood tests from all 66 books using the pinned corpus and runs the compiler and VM; no Scripture literals are committed to test sources. The whole-edition VM attempt exceeded the 64 MiB VM allocation cap; sharding allows all 66 books to be verified individually. The terminal entry checks and lints but native process acceptance remains pending (Clang unavailable in the development environment).

## Source and rights

Publisher: [eBible.org WEBP](https://ebible.org/bible/details.php?id=engwebp), [public-domain notice](https://ebible.org/engwebp/copyright.htm). The Scripture is separate from the MIT-licensed software. The original archive SHA-256 is `5f81ef341eb4e8306a33b4a56a56b6439000d7174aceedac5729a9f433ebb868`. The generated full JSON SHA-256 is `d16eb76246b03b9cf0fb2903b177bd5e4ddce33b397a4111ae27c35b62106e51`. No NASB 1995 text redistributed. Caller-supplied authorized translations may use the generic `load_json` API.

Pre-alpha. [Ecosystem roadmap](https://github.com/SamiAhmed7777/bloodline/blob/main/ECOSYSTEM.md). MIT software license.
