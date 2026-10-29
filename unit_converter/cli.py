"""Command-line interface for unit-converter."""
import argparse
import csv
import sys

from .core import UNITS, convert, convert_column, parse_quantity


def main(argv=None):
    ap = argparse.ArgumentParser(prog="unit-converter", description="Convert scientific units (values or CSV columns).")
    ap.add_argument("quantity", nargs="?", help="e.g. '5 mg' (converts a single value)")
    ap.add_argument("--to", help="target unit")
    ap.add_argument("--from", dest="from_unit", help="source unit (if not in the value)")
    ap.add_argument("--mw", type=float, help="molar mass in g/mol for mass/amount conversions")
    ap.add_argument("--csv", help="CSV file to convert")
    ap.add_argument("-c", "--column", action="append", default=[], help="column to convert (repeatable)")
    ap.add_argument("--suffix", default="", help="write converted values to new columns named <col><suffix>")
    ap.add_argument("-d", "--digits", type=int)
    ap.add_argument("-o", "--output")
    ap.add_argument("--list", action="store_true", help="list supported units")
    args = ap.parse_args(argv)
    if args.list:
        for dim, table in UNITS.items():
            print("%-20s %s" % (dim, " ".join(table)))
        print("%-20s K C F" % "temperature")
        return 0
    if not args.to:
        ap.error("--to is required")
    if args.csv:
        with open(args.csv, encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            rows, fields = list(reader), list(reader.fieldnames)
        total = 0
        for c in args.column:
            new = c + args.suffix if args.suffix else c
            rows, fails = convert_column(rows, c, args.from_unit, args.to, args.mw, args.digits, new)
            if new not in fields:
                fields.append(new)
            total += fails
        fh = open(args.output, "w", newline="", encoding="utf-8") if args.output else sys.stdout
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
        if args.output:
            fh.close()
        if total:
            print("%d value(s) could not be converted" % total, file=sys.stderr)
        return 1 if total else 0
    if not args.quantity:
        ap.error("give a quantity or --csv")
    v, u = parse_quantity(args.quantity)
    res = convert(v, u or args.from_unit, args.to, args.mw)
    print("%s %s" % (round(res, args.digits) if args.digits is not None else "%.6g" % res, args.to))
    return 0
