# localehold

Catch lost Roblox translations before uploading a CSV.

```sh
localehold incoming.csv --before approved.csv --require-all
```

Compare UTF-8 exports before upload. Output gives counts, row end lines, key, locale, missing and extra tokens. Entry identity is `(Key, Source, Context)` per [LocalizationTable](https://create.roblox.com/docs/reference/engine/classes/LocalizationTable). No translations are written back.

## Quick start

Python 3.11+ with no runtime dependencies. From this folder, use a virtual environment if installing. The demo creates synthetic inputs in a temporary directory, runs the real CLI and cleans up.

```sh
python demo.py
python localehold.py --help
python -m pip install .
localehold --version
```

## Scope and exit codes

Exit 1 for removed entries/locales, blank regressions, placeholder differences or requested blanks; 0 otherwise. All columns other than Key, Source, Context and Example are treated as locales. The Source header is required. Source edits count as removals of old identities. Exact braced token multiset comparison permits reordering, flags format changes and may flag literal braces or intentional repetition. No language-quality or cloud-state checks. Use `--compact` for JSON Lines pipelines. Exit 2 means invalid input or usage. Review filenames or other identifiers before sharing output.

## Why this exists

[Roblox developer report, April 2026](https://devforum.roblox.com/t/localization-csv-input-error/4560930): blank cells replaced translations after a round trip. Creator Hub is the editor. Compare two local versions before upload, not after publication, and check [dynamic tokens](https://create.roblox.com/docs/production/localization/translate-dynamic-content).

## Development

```sh
python -m unittest -v
python demo.py --installed
```

The latter runs the installed command from a clean working directory. CI uses Linux, Windows and macOS. MIT licensed.

