#!/usr/bin/env python3
"""
main.py  –  Boolean-Expression to Three-Address Code (TAC) Translator.

Usage
-----
    Interactive mode:
        python main.py

    Single expression (command-line argument):
        python main.py "NOT a OR (b AND c)"

    Batch file (one expression per line):
        python main.py --file expressions.txt
"""

import sys
import os

# Allow importing from the same directory regardless of cwd
sys.path.insert(0, os.path.dirname(__file__))

from parser import Parser, ParseError


# ─────────────────────────────────────────────
#  Core translate function
# ─────────────────────────────────────────────

def translate(source: str) -> str:
    """
    Translate a Boolean expression string into TAC.

    Returns a formatted string with all TAC instructions.
    Raises ParseError on syntax errors.
    """
    p      = Parser()
    result = p.parse(source.strip())
    code   = p.get_tac()

    if not code:
        # Single-operand expression (e.g. just "true") – no instructions needed
        return f"# result is directly: {result}"
    return code


# ─────────────────────────────────────────────
#  Pretty-print helper
# ─────────────────────────────────────────────

def run_expression(expr: str, label: str = ""):
    banner = f"  Expression: {expr}"
    if label:
        banner = f"  [{label}] {expr}"
    print("─" * 60)
    print(banner)
    print("─" * 60)
    try:
        tac = translate(expr)
        print(tac)
    except ParseError as exc:
        print(f"  ERROR: {exc}")
    print()


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────

def main():
    args = sys.argv[1:]

    # ── batch file mode ───────────────────────
    if args and args[0] == "--file":
        if len(args) < 2:
            print("Usage: python main.py --file <filename>")
            sys.exit(1)
        filepath = args[1]
        try:
            with open(filepath) as fh:
                lines = [ln.strip() for ln in fh if ln.strip()]
        except FileNotFoundError:
            print(f"File not found: {filepath}")
            sys.exit(1)
        print(f"\n=== Batch translation from '{filepath}' ===\n")
        for i, line in enumerate(lines, 1):
            run_expression(line, label=f"#{i}")
        return

    # ── single expression from CLI ────────────
    if args:
        expr = " ".join(args)
        print()
        run_expression(expr)
        return

    # ── interactive REPL ──────────────────────
    print("=" * 60)
    print("  Boolean → TAC Translator  (type 'exit' to quit)")
    print("=" * 60)
    print("  Operators:  NOT  AND  OR  XOR")
    print("  Literals :  true  false")
    print("  Example  :  NOT a OR (b AND c)")
    print()

    while True:
        try:
            expr = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not expr:
            continue
        if expr.lower() in ("exit", "quit", "q"):
            print("Bye!")
            break

        run_expression(expr)


if __name__ == "__main__":
    main()
