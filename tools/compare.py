"""Compare what a learner wrote with what an exercise asks for, whatever the spelling."""

from __future__ import annotations

import ast
import re

from evaluate import CannotEvaluate, parse

SECONDS = {"s": 1, "sec": 1, "second": 1, "seconds": 1, "min": 60, "minute": 60, "minutes": 60,
           "h": 3600, "hour": 3600, "hours": 3600, "d": 86400, "day": 86400, "days": 86400}
FLIPPED = {"<=": ">=", ">=": "<=", "<": ">", ">": "<", "==": "==", "!=": "!="}
OPERATORS = {ast.LtE: "<=", ast.GtE: ">=", ast.Lt: "<", ast.Gt: ">", ast.Eq: "==", ast.NotEq: "!="}


def number(text: str | None) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def duration(trigger: str | None) -> float | None:
    """The seconds in a time event, such as after(15 min), or None."""
    match = re.fullmatch(r"after\s*\(\s*([\d.]+)\s*([A-Za-z]+)\s*\)", trigger or "")
    if not match or match[2].lower() not in SECONDS or number(match[1]) is None:
        return None
    return number(match[1]) * SECONDS[match[2].lower()]


def same_trigger(a: str | None, b: str | None) -> bool:
    if duration(a) is not None and duration(b) is not None:
        return abs(duration(a) - duration(b)) < 1e-9
    return re.sub(r"\s", "", a or "") == re.sub(r"\s", "", b or "")


def comparison(expression: str | None) -> tuple[str, str, float | str] | None:
    """`0.5 >= x` and `(x <= 0.5)` as ("x", "<=", 0.5). None for anything more complex."""
    try:
        node = parse(expression or "")
    except CannotEvaluate:
        return None
    if not isinstance(node, ast.Compare) or len(node.ops) != 1 or type(node.ops[0]) not in OPERATORS:
        return None

    def side(part):
        if isinstance(part, ast.UnaryOp) and isinstance(part.op, (ast.USub, ast.UAdd)) and isinstance(part.operand, ast.Constant):
            bound = side(part.operand)
            return -bound if isinstance(part.op, ast.USub) and isinstance(bound, float) else bound
        if isinstance(part, ast.Constant) and type(part.value) in (int, float):
            try:
                return float(part.value)
            except OverflowError:
                return None
        return ast.unparse(part) if isinstance(part, (ast.Name, ast.Attribute)) else None

    left, op, right = side(node.left), OPERATORS[type(node.ops[0])], side(node.comparators[0])
    if left is None or right is None:
        return None
    if isinstance(left, float):
        left, op, right = right, FLIPPED[op], left
    return None if isinstance(left, float) else (left, op, right)


def same_guard(guard: str | None, wanted: str) -> bool:
    a, b = comparison(guard), comparison(wanted)
    return a is not None and (a == b or (isinstance(a[2], str) and (a[2], FLIPPED[a[1]], a[0]) == b))


def one(multiplicity: str | None) -> bool:
    return (multiplicity or "1") in ("1", "1..1")
