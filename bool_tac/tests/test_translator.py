#!/usr/bin/env python3
"""
tests/test_translator.py – Unit + integration tests for the Boolean TAC Translator.

Run with:
    python -m pytest tests/test_translator.py -v
or:
    python tests/test_translator.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from parser import Parser, ParseError


# ─────────────────────────────────────────────
#  Helper
# ─────────────────────────────────────────────

def tac_lines(source: str) -> list[str]:
    p = Parser()
    p.parse(source)
    return [ln.strip() for ln in p.get_tac().splitlines() if ln.strip()]


# ─────────────────────────────────────────────
#  Test cases
# ─────────────────────────────────────────────

def test_simple_and():
    lines = tac_lines("a AND b")
    assert lines == ["t1 = a AND b"], lines

def test_simple_or():
    lines = tac_lines("a OR b")
    assert lines == ["t1 = a OR b"], lines

def test_simple_not():
    lines = tac_lines("NOT a")
    assert lines == ["t1 = NOT a"], lines

def test_not_precedence_over_and():
    # NOT a AND b  →  (NOT a) AND b
    lines = tac_lines("NOT a AND b")
    assert lines[0] == "t1 = NOT a", lines
    assert lines[1] == "t2 = t1 AND b", lines

def test_and_precedence_over_or():
    # a OR b AND c  →  a OR (b AND c)
    lines = tac_lines("a OR b AND c")
    assert lines[0] == "t1 = b AND c", lines
    assert lines[1] == "t2 = a OR t1", lines

def test_assignment_example():
    # NOT a OR (b AND c)
    lines = tac_lines("NOT a OR (b AND c)")
    assert lines[0] == "t1 = NOT a"
    assert lines[1] == "t2 = b AND c"
    assert lines[2] == "t3 = t1 OR t2", lines

def test_left_associativity_and():
    # a AND b AND c  →  (a AND b) AND c
    lines = tac_lines("a AND b AND c")
    assert lines[0] == "t1 = a AND b", lines
    assert lines[1] == "t2 = t1 AND c", lines

def test_left_associativity_or():
    # a OR b OR c  →  (a OR b) OR c
    lines = tac_lines("a OR b OR c")
    assert lines[0] == "t1 = a OR b", lines
    assert lines[1] == "t2 = t1 OR c", lines

def test_not_right_associativity():
    # NOT NOT a  →  NOT (NOT a)
    lines = tac_lines("NOT NOT a")
    assert lines[0] == "t1 = NOT a", lines
    assert lines[1] == "t2 = NOT t1", lines

def test_xor_same_precedence_as_or():
    # a XOR b AND c  →  a XOR (b AND c)
    lines = tac_lines("a XOR b AND c")
    assert lines[0] == "t1 = b AND c", lines
    assert lines[1] == "t2 = a XOR t1", lines

def test_xor_left_associative():
    # a XOR b XOR c  →  (a XOR b) XOR c
    lines = tac_lines("a XOR b XOR c")
    assert lines[0] == "t1 = a XOR b", lines
    assert lines[1] == "t2 = t1 XOR c", lines

def test_parentheses_override():
    lines = tac_lines("(a OR b) AND c")
    assert lines[0] == "t1 = a OR b", lines
    assert lines[1] == "t2 = t1 AND c", lines

def test_literals():
    lines = tac_lines("true AND false")
    assert lines == ["t1 = true AND false"], lines

def test_rubric_case_1():
    # a AND b OR NOT c  →  AND first, then NOT, then OR
    lines = tac_lines("a AND b OR NOT c")
    # Expected:
    #   t1 = a AND b
    #   t2 = NOT c
    #   t3 = t1 OR t2
    assert lines[0] == "t1 = a AND b", lines
    assert lines[1] == "t2 = NOT c", lines
    assert lines[2] == "t3 = t1 OR t2", lines

def test_rubric_case_2():
    # NOT (a OR b) AND (c OR d)
    lines = tac_lines("NOT (a OR b) AND (c OR d)")
    # Expected:
    #   t1 = a OR b
    #   t2 = NOT t1
    #   t3 = c OR d
    #   t4 = t2 AND t3
    assert lines[0] == "t1 = a OR b", lines
    assert lines[1] == "t2 = NOT t1", lines
    assert lines[2] == "t3 = c OR d", lines
    assert lines[3] == "t4 = t2 AND t3", lines

def test_rubric_case_3():
    # x XOR y AND z  →  x XOR (y AND z)
    lines = tac_lines("x XOR y AND z")
    assert lines[0] == "t1 = y AND z", lines
    assert lines[1] == "t2 = x XOR t1", lines

def test_invalid_token():
    try:
        tac_lines("a + b")
        assert False, "Should have raised"
    except ParseError:
        pass

def test_unexpected_eof():
    try:
        tac_lines("a AND")
        assert False, "Should have raised"
    except ParseError:
        pass

def test_mismatched_paren():
    try:
        tac_lines("(a AND b")
        assert False, "Should have raised"
    except ParseError:
        pass


# ─────────────────────────────────────────────
#  Runner (without pytest)
# ─────────────────────────────────────────────

if __name__ == "__main__":
    tests = [
        test_simple_and, test_simple_or, test_simple_not,
        test_not_precedence_over_and, test_and_precedence_over_or,
        test_assignment_example, test_left_associativity_and,
        test_left_associativity_or, test_not_right_associativity,
        test_xor_same_precedence_as_or, test_xor_left_associative,
        test_parentheses_override, test_literals,
        test_rubric_case_1, test_rubric_case_2, test_rubric_case_3,
        test_invalid_token, test_unexpected_eof, test_mismatched_paren,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"  ERROR {t.__name__}: {e}")
            failed += 1
    print(f"\n{passed}/{passed+failed} tests passed.")
    sys.exit(0 if failed == 0 else 1)
