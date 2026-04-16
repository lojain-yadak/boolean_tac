"""
lexer.py  –  Tokenizer for the Boolean-expression language.

Recognised tokens
-----------------
AND, OR, NOT, XOR        – keyword operators
true, false              – Boolean literals
IDENTIFIER               – [a-zA-Z_][a-zA-Z0-9_]*  (not a keyword)
LPAREN / RPAREN          – ( )
EOF                      – synthetic end-of-input marker
"""

from enum import Enum, auto


# ─────────────────────────────────────────────
#  Token types
# ─────────────────────────────────────────────

class TokenType(Enum):
    AND        = auto()
    OR         = auto()
    NOT        = auto()
    XOR        = auto()
    LPAREN     = auto()
    RPAREN     = auto()
    TRUE       = auto()
    FALSE      = auto()
    IDENTIFIER = auto()
    EOF        = auto()


# ─────────────────────────────────────────────
#  Token dataclass
# ─────────────────────────────────────────────

class Token:
    __slots__ = ("type", "value", "pos")

    def __init__(self, type_: TokenType, value: str, pos: int = -1):
        self.type  = type_
        self.value = value
        self.pos   = pos          # character offset in source (for error msgs)

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, pos={self.pos})"


# ─────────────────────────────────────────────
#  Lexer error
# ─────────────────────────────────────────────

class LexerError(Exception):
    pass


# ─────────────────────────────────────────────
#  Keyword table
# ─────────────────────────────────────────────

_KEYWORDS: dict[str, TokenType] = {
    "AND"  : TokenType.AND,
    "OR"   : TokenType.OR,
    "NOT"  : TokenType.NOT,
    "XOR"  : TokenType.XOR,
    "true" : TokenType.TRUE,
    "false": TokenType.FALSE,
}


# ─────────────────────────────────────────────
#  Lexer class
# ─────────────────────────────────────────────

class Lexer:
    """Converts a source string into a flat list of Token objects."""

    def __init__(self, source: str):
        self._source = source
        self._tokens: list[Token] = []
        self._tokenize()

    # ── public interface ──────────────────────

    def get_tokens(self) -> list[Token]:
        return list(self._tokens)

    # ── internals ─────────────────────────────

    def _tokenize(self):
        src = self._source
        i   = 0
        n   = len(src)

        while i < n:
            ch = src[i]

            # whitespace – skip
            if ch.isspace():
                i += 1
                continue

            # parentheses
            if ch == '(':
                self._tokens.append(Token(TokenType.LPAREN, '(', i))
                i += 1
                continue
            if ch == ')':
                self._tokens.append(Token(TokenType.RPAREN, ')', i))
                i += 1
                continue

            # identifiers / keywords
            if ch.isalpha() or ch == '_':
                j = i
                while j < n and (src[j].isalnum() or src[j] == '_'):
                    j += 1
                word = src[i:j]
                ttype = _KEYWORDS.get(word, TokenType.IDENTIFIER)
                self._tokens.append(Token(ttype, word, i))
                i = j
                continue

            # anything else is illegal
            raise LexerError(
                f"Illegal character {ch!r} at position {i} "
                f"in input: {src!r}"
            )

        self._tokens.append(Token(TokenType.EOF, "", n))
