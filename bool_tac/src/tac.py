"""
tac.py  –  Three-Address Code (TAC) generator / instruction store.

Each emitted instruction has one of two shapes:

    Binary:   result = arg1 OP arg2
    Unary:    result = OP arg1

Temporary variables are named  t1, t2, t3, …
"""


class Instruction:
    """A single TAC instruction."""

    __slots__ = ("result", "op", "arg1", "arg2")

    def __init__(self, result: str, op: str, arg1: str, arg2: str | None = None):
        self.result = result
        self.op     = op
        self.arg1   = arg1
        self.arg2   = arg2          # None → unary instruction

    def __str__(self):
        if self.arg2 is not None:
            return f"{self.result} = {self.arg1} {self.op} {self.arg2}"
        return f"{self.result} = {self.op} {self.arg1}"

    def __repr__(self):
        return f"Instruction({self!s})"


class TACGenerator:
    """Manages a counter for fresh temporaries and accumulates instructions."""

    def __init__(self):
        self._count       = 0
        self.instructions : list[Instruction] = []

    # ── public interface ──────────────────────

    def new_temp(self) -> str:
        """Return the next unique temporary variable name."""
        self._count += 1
        return f"t{self._count}"

    def emit_binary(self, op: str, arg1: str, arg2: str) -> str:
        """Emit  result = arg1 OP arg2  and return result."""
        result = self.new_temp()
        self.instructions.append(Instruction(result, op, arg1, arg2))
        return result

    def emit_unary(self, op: str, arg1: str) -> str:
        """Emit  result = OP arg1  and return result."""
        result = self.new_temp()
        self.instructions.append(Instruction(result, op, arg1))
        return result

    def get_code(self) -> str:
        """Return all instructions as a formatted string."""
        return "\n".join(str(ins) for ins in self.instructions)

    def reset(self):
        """Clear all state (useful for running multiple expressions)."""
        self._count       = 0
        self.instructions = []
