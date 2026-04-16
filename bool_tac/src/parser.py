"""
parser.py  –  Recursive-Descent Parser with Syntax-Directed TAC Translation.

Grammar (after left-recursion elimination & precedence encoding)
----------------------------------------------------------------

    expr    →  term  rest_expr
    rest_expr → ( OR | XOR ) term rest_expr
              | ε

    term    →  factor  rest_term
    rest_term → AND factor rest_term
              | ε

    factor  →  NOT factor
              | atom

    atom    →  IDENTIFIER
              | TRUE
              | FALSE
              | LPAREN expr RPAREN

Precedence (highest → lowest)
------------------------------
  1. NOT      (right-associative, unary prefix)
  2. AND      (left-associative, binary)
  3. OR / XOR (left-associative, binary, equal precedence)
"""

from lexer import Lexer, Token, TokenType, LexerError
from tac   import TACGenerator


# ─────────────────────────────────────────────
#  Parse error
# ─────────────────────────────────────────────

class ParseError(Exception):
    pass


# ─────────────────────────────────────────────
#  Parser
# ─────────────────────────────────────────────

class Parser:
    """
    Top-down (recursive-descent) parser.

    Calling  parse(source)  returns the name of the final TAC variable
    that holds the result, and populates  self.tac  with all instructions.
    """

    def __init__(self):
        self.tac    = TACGenerator()
        self._tokens: list[Token] = []
        self._pos   = 0

    # ── public entry point ────────────────────

    def parse(self, source: str) -> str:
        """Tokenise + parse + generate TAC.  Returns the result operand."""
        self.tac.reset()
        try:
            self._tokens = Lexer(source).get_tokens()
        except LexerError as exc:
            raise ParseError(str(exc)) from exc

        self._pos = 0
        result    = self._expr()

        if self._current().type != TokenType.EOF:
            tok = self._current()
            raise ParseError(
                f"Unexpected token {tok.value!r} at position {tok.pos}"
            )
        return result

    def get_tac(self) -> str:
        return self.tac.get_code()

    # ── token navigation ──────────────────────

    def _current(self) -> Token:
        return self._tokens[self._pos]

    def _consume(self, expected: TokenType | None = None) -> Token:
        tok = self._current()
        if expected is not None and tok.type != expected:
            raise ParseError(
                f"Expected {expected.name}, got {tok.type.name} "
                f"({tok.value!r}) at position {tok.pos}"
            )
        self._pos += 1
        return tok

    # ── grammar rules ─────────────────────────

    # expr → term rest_expr
    def _expr(self) -> str:
        left = self._term()
        return self._rest_expr(left)

    # rest_expr → (OR | XOR) term rest_expr | ε
    def _rest_expr(self, left: str) -> str:
        while self._current().type in (TokenType.OR, TokenType.XOR):
            op_tok = self._consume()            # consume OR / XOR
            op     = op_tok.value               # "OR" or "XOR"
            right  = self._term()
            left   = self.tac.emit_binary(op, left, right)
        return left

    # term → factor rest_term
    def _term(self) -> str:
        left = self._factor()
        return self._rest_term(left)

    # rest_term → AND factor rest_term | ε
    def _rest_term(self, left: str) -> str:
        while self._current().type == TokenType.AND:
            self._consume()                     # consume AND
            right = self._factor()
            left  = self.tac.emit_binary("AND", left, right)
        return left

    # factor → NOT factor | atom
    def _factor(self) -> str:
        if self._current().type == TokenType.NOT:
            self._consume()                     # consume NOT
            operand = self._factor()            # right-associative recursion
            return self.tac.emit_unary("NOT", operand)
        return self._atom()

    # atom → IDENTIFIER | TRUE | FALSE | LPAREN expr RPAREN
    def _atom(self) -> str:
        tok = self._current()

        if tok.type in (TokenType.IDENTIFIER, TokenType.TRUE, TokenType.FALSE):
            self._consume()
            return tok.value                    # leaf – no instruction emitted

        if tok.type == TokenType.LPAREN:
            self._consume(TokenType.LPAREN)
            result = self._expr()
            self._consume(TokenType.RPAREN)
            return result

        raise ParseError(
            f"Unexpected token {tok.type.name} ({tok.value!r}) "
            f"at position {tok.pos}; expected operand or '('"
        )
