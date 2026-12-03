"""CLI entry point. All collection is local and read-only."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .assessment import assess_document, load_policy
from .model import load_document, new_document, save_document
from .reporting import export_csv, markdown_report
from .scanner import scan_path


def _output_flags(parser, required=False):
    parser.add_argument("--out", type=Path, required=required, help="Output file; existing files require --force.")
    parser.add_argument("--force", action="store_true", help="Replace an existing output file.")


def _write(content: str, path: Path | None, force: bool):
    if path is None:
        sys.stdout.write(content)
        return
    with path.open("w" if force else "x", encoding="utf-8", newline="") as handle:
        handle.write(content)
    print(f"Wrote {path}", file=sys.stderr)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="r7-pqc", description="Local cryptographic evidence discovery and explainable PQC migration triage.")
    root.add_argument("--version", action="version", version=f"r7-pqc {__version__}")
    commands = root.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create an empty versioned engagement inventory.")
    init.add_argument("--organization", default="")
    init.add_argument("--mode", choices=("internal", "contracted", "volunteer"), default="internal")
    _output_flags(init, True)
    scan = commands.add_parser("scan-path", help="Collect bounded local source and public-certificate evidence.")
    scan.add_argument("path", type=Path, help="Explicit directory root; symlinks are skipped.")
    scan.add_argument("--organization", default="")
    scan.add_argument("--mode", choices=("internal", "contracted", "volunteer"), default="internal")
    scan.add_argument("--max-files", type=int, default=5000)
    scan.add_argument("--max-bytes", type=int, default=2 * 1024 * 1024, help="Per-file byte limit (default: 2097152).")
    _output_flags(scan, True)
    validate = commands.add_parser("validate", help="Validate a complete version 1.0 inventory.")
    validate.add_argument("inventory", type=Path)
    for name, help_text in (("assess", "Produce a separate JSON triage report; does not alter inventory."),
                            ("report", "Render an engagement report as Markdown."),
                            ("export-csv", "Export an asset table with spreadsheet-formula protection.")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("inventory", type=Path)
        _output_flags(command, name == "export-csv")
    return root


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if hasattr(args, "out") and args.out is not None and hasattr(args, "inventory"):
            if args.out.resolve() == args.inventory.resolve():
                raise ValueError("Output must not replace the input inventory. Use a separate path.")
        if args.command == "init":
            document = new_document(args.organization, args.mode)
            document["sources"] = load_policy()["sources"]
            _write(json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n", args.out, args.force)
        elif args.command == "scan-path":
            if args.out.exists() and not args.force:
                raise FileExistsError(f"Output exists: {args.out}; choose another path or use --force.")
            document = scan_path(args.path, max_files=args.max_files, max_bytes=args.max_bytes,
                                 organization=args.organization, mode=args.mode)
            document["sources"] = load_policy()["sources"]
            from .model import validate_document
            errors = validate_document(document)
            if errors:
                raise ValueError("Collected inventory exceeds schema constraints: " + "; ".join(errors[:5]))
            _write(json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n", args.out, args.force)
            count = len(document["assets"])
            print(f"Recorded {count} metadata/source leads. Coverage is partial; review collector limits and skipped files.", file=sys.stderr)
        else:
            document = load_document(args.inventory)
            if args.command == "validate":
                print(f"Valid schema 1.0 inventory: {len(document['assets'])} assets. Validation is structural, not a security assessment.")
            elif args.command == "assess":
                _write(json.dumps(assess_document(document), indent=2, ensure_ascii=False, allow_nan=False) + "\n", args.out, args.force)
            elif args.command == "report":
                _write(markdown_report(document), args.out, args.force)
            elif args.command == "export-csv":
                _write(export_csv(document), args.out, args.force)
        return 0
    except (OSError, ValueError, UnicodeError, RecursionError) as error:
        print(f"r7-pqc: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
