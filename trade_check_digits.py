#!/usr/bin/env python3
"""Validate the check digits printed on shipping documents: container numbers, air waybills and GTIN barcodes.

No dependencies. Use it as a module, or on a column of a CSV file:

    python trade_check_digits.py container CSQU3054383
    python trade_check_digits.py container --csv shipments.csv --column container_no
"""
import argparse
import csv
import re
import sys

# ISO 6346 letter values: count up from 10 and skip every multiple of 11.
_LETTERS = {}
_value = 10
for _char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if _value % 11 == 0:
        _value += 1
    _LETTERS[_char] = _value
    _value += 1


def _clean(text):
    return re.sub(r"[\s\-./]", "", str(text)).upper()


def container_check_digit(first_ten):
    """ISO 6346: owner prefix, category letter (U, J or Z) and six digits -> check digit."""
    s = _clean(first_ten)
    if not re.fullmatch(r"[A-Z]{3}[UJZ][0-9]{6}", s):
        raise ValueError("expected three letters, then U, J or Z, then six digits")
    total = sum((_LETTERS.get(c) or int(c)) * 2 ** i for i, c in enumerate(s))
    return total % 11 % 10


def awb_check_digit(serial):
    """Air waybill: seven-digit serial number -> check digit (remainder after division by 7)."""
    s = _clean(serial)
    if not re.fullmatch(r"[0-9]{7}", s):
        raise ValueError("expected seven digits")
    return int(s) % 7


def gtin_check_digit(body):
    """GTIN-8, -12, -13, -14 or an 18-digit SSCC without its last digit -> check digit."""
    s = _clean(body)
    if not re.fullmatch(r"[0-9]+", s) or len(s) not in (7, 11, 12, 13, 17):
        raise ValueError("expected 7, 11, 12, 13 or 17 digits")
    total = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(s)))
    return -total % 10


def _split(kind, s):
    """Return (part before the check digit, given check digit) or None if the shape is wrong."""
    if kind == "container" and re.fullmatch(r"[A-Z]{3}[UJZ][0-9]{7}", s):
        return s[:10], int(s[10])
    if kind == "awb" and re.fullmatch(r"[0-9]{11}", s):
        return s[3:10], int(s[10])
    if kind == "gtin" and re.fullmatch(r"[0-9]+", s) and len(s) in (8, 12, 13, 14, 18):
        return s[:-1], int(s[-1])
    return None


_FUNCTIONS = {"container": container_check_digit, "awb": awb_check_digit, "gtin": gtin_check_digit}


def is_valid(kind, number):
    """True if the number has the right shape and its check digit matches."""
    parts = _split(kind, _clean(number))
    return bool(parts) and _FUNCTIONS[kind](parts[0]) == parts[1]


def suggest(kind, number):
    """Valid numbers one swap of neighbouring characters away, plus O/0, I/1, S/5 and B/8 mix-ups.

    These are candidates to compare with a photo or the original document, never automatic corrections.
    """
    s = _clean(number)
    found = set()
    if kind == "container":
        fixed = s[:4].translate(str.maketrans("0158", "OISB")) + s[4:].translate(str.maketrans("OISB", "0158"))
        found.add(fixed)
    else:
        fixed = s.translate(str.maketrans("OISB", "0158"))
        found.add(fixed)
    for i in range(len(fixed) - 1):
        found.add(fixed[:i] + fixed[i + 1] + fixed[i] + fixed[i + 2:])
    found.discard(s)
    return sorted(x for x in found if is_valid(kind, x))


def check(kind, number):
    """Return (status, detail). Status is ok, wrong_check_digit or wrong_format."""
    s = _clean(number)
    parts = _split(kind, s)
    if not parts:
        return "wrong_format", "possible: " + ", ".join(suggest(kind, s)) if suggest(kind, s) else ""
    expected = _FUNCTIONS[kind](parts[0])
    if expected == parts[1]:
        return "ok", ""
    detail = "expected %d, found %d" % (expected, parts[1])
    options = suggest(kind, s)
    return "wrong_check_digit", detail + ("; possible: " + ", ".join(options) if options else "")


def main(argv=None):
    p = argparse.ArgumentParser(description="Validate container, air waybill and barcode check digits.")
    p.add_argument("kind", choices=sorted(_FUNCTIONS))
    p.add_argument("numbers", nargs="*")
    p.add_argument("--csv", help="CSV file to read")
    p.add_argument("--column", help="column that holds the numbers")
    a = p.parse_args(argv)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["row", "number", "status", "detail"])
    items = [(i, n) for i, n in enumerate(a.numbers, 1)]
    if a.csv:
        with open(a.csv, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if a.column not in (reader.fieldnames or []):
                p.error("column not found: %s" % a.column)
            items = [(i, r[a.column] or "") for i, r in enumerate(reader, 2)]
    bad = 0
    for i, n in items:
        status, detail = check(a.kind, n)
        bad += status != "ok"
        out.writerow([i, n, status, detail])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
