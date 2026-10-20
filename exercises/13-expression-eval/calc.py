"""Safe arithmetic expression evaluator using shunting-yard and RPN."""

from __future__ import annotations

import re

_TOKEN_RE = re.compile(r"\d+(?:\.\d+)?|[+\-*/()]")
_PREC = {"+": 1, "-": 1, "*": 2, "/": 2}


def evaluate_expression(expr: str) -> float:
    """Evaluate `+`, `-`, `*`, `/` and parentheses without calling `eval`."""
    tokens = _TOKEN_RE.findall(expr.replace(" ", ""))
    if "".join(tokens) != expr.replace(" ", ""):
        raise ValueError(f"unsupported token in {expr!r}")

    output: list[str] = []
    ops: list[str] = []
    for tok in tokens:
        if tok[0].isdigit():
            output.append(tok)
        elif tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if not ops:
                raise ValueError("mismatched parentheses")
            ops.pop()
        else:
            while ops and ops[-1] in _PREC and _PREC[ops[-1]] >= _PREC[tok]:
                output.append(ops.pop())
            ops.append(tok)

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("mismatched parentheses")
        output.append(op)

    stack: list[float] = []
    for tok in output:
        if tok[0].isdigit():
            stack.append(float(tok))
        else:
            b, a = stack.pop(), stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            else:
                stack.append(a / b)
    if len(stack) != 1:
        raise ValueError("invalid expression")
    return stack[0]
