# Blood Bible

Scripture reading and search library in native Blood.

## Implemented

Translation metadata, validated JSON edition loading, exact book/chapter/verse lookup, complete passage extraction and ASCII case-insensitive text search. Canonical book numbers 1–66.

## Verify

Blood 0.0.27 (b574eb11):

```sh
blood check
blood lint
blood test --engine vm
```

Three executable VM tests exercise the application-specific API.

## Limits

Sample verse only, not a complete bundled Bible. The loader accepts caller-supplied authorized verse data; no full translation has been imported or completeness verified. No NASB 1995 text redistributed. Next: official public-domain full-text import, chapter/book navigation, bookmarks, red-letter data and accessible offline reading.

## Scripture source

The one-verse example is from the public-domain World English Bible Updated, [John 14](https://ebible.org/study/content/texts/engwebu/JN14.html). The edition source is included in the JSON. The Bible text is separate from the MIT-licensed software. Load authorized translations into the same schema; never redistribute a licensed translation without permission.

Pre-alpha development library. [Ecosystem roadmap](https://github.com/SamiAhmed7777/bloodline/blob/main/ECOSYSTEM.md). MIT software license.
