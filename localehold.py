import argparse
import csv
import json
import re
from collections import Counter

META = {"Key", "Source", "Context", "Example"}


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as src:
        reader = csv.reader(src, strict=True)
        headers = [x.strip() for x in next(reader, [])]
        if (
            "Source" not in headers
            or "" in headers
            or len(set(headers)) != len(headers)
        ):
            raise ValueError("need a Source column and unique nonempty headers")
        locales = sorted(set(headers) - META)
        if not locales:
            raise ValueError("no locale columns")
        table = {}
        for cells in reader:
            if not cells:
                continue
            if len(cells) != len(headers):
                raise ValueError(
                    f"line {reader.line_num}: expected {len(headers)} fields"
                )
            row = dict(zip(headers, cells))
            key = tuple(row.get(field, "") for field in ("Key", "Source", "Context"))
            if not any(x.strip() for x in key[:2]) or key in table:
                raise ValueError(f"line {reader.line_num}: empty or duplicate entry")
            table[key] = (reader.line_num, row)
    return locales, table


def tokens(value):
    return Counter(re.findall(r"\{[^{}\r\n]+\}", value))


def run(args):
    locales, rows = read(args.csv)
    old_locales, baseline = read(args.before) if args.before else ([], {})
    issues = []
    filled = Counter()
    for locale in sorted(set(old_locales) - set(locales)):
        issues.append({"problem": "removed locale", "locale": locale})
    for key, (line, row) in baseline.items():
        if key not in rows:
            issues.append({"problem": "removed entry", "old_line": line, "key": key[0]})
    for key, (line, row) in rows.items():
        previous = baseline.get(key, (0, {}))[1]
        source = tokens(key[1])
        for locale in locales:
            value = row[locale].strip()
            meta = {"line": line, "locale": locale, "key": key[0]}
            if not value:
                if previous.get(locale, "").strip():
                    issues.append(dict(problem="cleared translation", **meta))
                elif args.require_all:
                    issues.append(dict(problem="missing translation", **meta))
                continue
            filled[locale] += 1
            actual = tokens(value)
            if key[1] and actual != source:
                issues.append(
                    dict(
                        problem="placeholder mismatch",
                        missing=sorted((source - actual).elements()),
                        extra=sorted((actual - source).elements()),
                        **meta,
                    )
                )
    return {
        "entries": len(rows),
        "filled": {x: filled[x] for x in locales},
        "issues": issues,
    }, bool(issues)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Catch lost Roblox translations before uploading a CSV."
    )
    parser.add_argument("--version", action="version", version="localehold 0.1.0")
    parser.add_argument("--compact", action="store_true", help="emit single-line JSON")
    parser.add_argument("csv", help="CSV to audit")
    parser.add_argument("--before", help="earlier known-good CSV")
    parser.add_argument(
        "--require-all", action="store_true", help="also report existing blanks"
    )
    args = parser.parse_args(argv)
    try:
        data, flagged = run(args)
        print(json.dumps(data, indent=None if args.compact else 2, allow_nan=False))
        return 1 if flagged else 0
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        OSError,
        OverflowError,
        RecursionError,
        csv.Error,
    ) as exc:
        parser.error(
            str(exc)
            if isinstance(exc, (ValueError, OSError))
            else "invalid input structure: " + type(exc).__name__
        )


if __name__ == "__main__":
    raise SystemExit(main())
