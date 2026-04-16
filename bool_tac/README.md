# Boolean Logic → Three-Address Code (TAC) Translator

A pure-Python implementation of a compiler front-end that converts Boolean
expressions into Three-Address Code (TAC) intermediate representation.

---

## Requirements

- Python 3.10 or higher (uses `str | None` union syntax)
- No third-party packages required

---

## Project Structure

```
bool_tac/
├── src/
│   ├── lexer.py      – Tokeniser (Lexical Analyser)
│   ├── tac.py        – TAC instruction store & generator
│   ├── parser.py     – Recursive-Descent Parser with SDT actions
│   └── main.py       – CLI entry point / REPL
├── tests/
│   └── test_translator.py  – 19 unit/integration tests
├── docs/
│   ├── grammar.txt   – Formal CFG + SDT scheme
│   └── test_report.txt – TAC output for all required cases
└── README.md
```

---

## How to Run

### 1. Interactive REPL
```bash
python src/main.py
```
Type any Boolean expression and press Enter:
```
>> NOT a OR (b AND c)
────────────────────────────────────────────────────────────
  Expression: NOT a OR (b AND c)
────────────────────────────────────────────────────────────
t1 = NOT a
t2 = b AND c
t3 = t1 OR t2
```

### 2. Single Expression (command-line argument)
```bash
python src/main.py "a AND b OR NOT c"
```

### 3. Batch File (one expression per line)
```bash
python src/main.py --file my_expressions.txt
```

### 4. Run the Test Suite
```bash
python tests/test_translator.py
# or, if pytest is installed:
python -m pytest tests/test_translator.py -v
```

---

## Language Reference

### Operands
| Kind        | Examples                |
|-------------|-------------------------|
| Identifier  | `x`, `y`, `var_1`       |
| Boolean lit | `true`, `false`         |

### Operators
| Operator | Precedence | Associativity | Arity  |
|----------|------------|---------------|--------|
| `NOT`    | 1 (highest)| Right         | Unary  |
| `AND`    | 2          | Left          | Binary |
| `OR`     | 3 (lowest) | Left          | Binary |
| `XOR`    | 3 (lowest) | Left          | Binary |

> `XOR` has the same precedence as `OR`.

### Grouping
Parentheses `( )` can override default precedence.

---

## TAC Output Format

| Instruction type | Format                   |
|------------------|--------------------------|
| Binary operation | `ti = arg1 OP arg2`      |
| Unary  operation | `ti = NOT arg1`          |

Temporaries are numbered sequentially: `t1`, `t2`, `t3`, …

---

## Quick Examples

```
a AND b OR NOT c
  → t1 = a AND b
    t2 = NOT c
    t3 = t1 OR t2

NOT (a OR b) AND (c OR d)
  → t1 = a OR b
    t2 = NOT t1
    t3 = c OR d
    t4 = t2 AND t3

x XOR y AND z
  → t1 = y AND z
    t2 = x XOR t1
```

---

## Grammar Summary

```
expr       →  term rest_expr
rest_expr  →  (OR | XOR) term rest_expr | ε
term       →  factor rest_term
rest_term  →  AND factor rest_term | ε
factor     →  NOT factor | atom
atom       →  IDENTIFIER | true | false | ( expr )
```

See `docs/grammar.txt` for the full CFG with SDT annotations.
