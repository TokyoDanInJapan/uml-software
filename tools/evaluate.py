"""Evaluate the derived attributes and the constraints of a UML model.

The expressions look like OCL, and use a small part of it: numbers, true and
false, + - * /, comparisons, and, or, not, paths such as
`locker.unlockLatency`, and `parts.memoryFootprint->sum()`.

UML data types have no arithmetic, so the course gives them one. Two values can
be added or compared only if they have the same type. A number in an expression
takes the type of the value beside it.
"""

from __future__ import annotations

import ast
import math
import operator
import re

from umlmodel import Model

ARITHMETIC = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
COMPARE = {ast.LtE: operator.le, ast.GtE: operator.ge, ast.Lt: operator.lt, ast.Gt: operator.gt,
           ast.Eq: operator.eq, ast.NotEq: operator.ne}
NUMBERS = {None, "Integer", "Real"}


class CannotEvaluate(Exception):
    pass


def parse(expression: str) -> ast.expr:
    if "sum_parts" in expression:
        raise CannotEvaluate(f"cannot read the expression '{expression}'")
    python = expression.replace("<>", "!=")
    python = re.sub(r"(?<![<>!=])=(?!=)", "==", python)
    python = re.sub(r"\bparts\s*\.\s*([A-Za-z_]\w*)\s*->\s*sum\(\s*\)", r"sum_parts(\1)", python)
    try:
        return ast.parse(python.strip(), mode="eval").body
    except (SyntaxError, ValueError):
        raise CannotEvaluate(f"cannot read the expression '{expression}'") from None


def names_in(expression: str) -> set[str]:
    """The first name of each path in an expression."""
    return {n.id for n in ast.walk(parse(expression)) if isinstance(n, ast.Name)} - {"true", "false", "sum_parts"}


def unit(type_name: str | None) -> str | None:
    return None if type_name in NUMBERS else type_name


def typed_value(model: Model, owner: str, attribute: str, seen: tuple = ()):
    """The value of an attribute of a type, and the unit of the value."""
    if (owner, attribute) in seen:
        raise CannotEvaluate(f"{owner}.{attribute} depends on itself")
    found = model.attribute(owner, attribute)
    if found is None:
        raise CannotEvaluate(f"{owner} has no attribute {attribute}")
    if found.default is None:
        raise CannotEvaluate(f"{owner}.{attribute} has no value")
    result, measured = typed(model, owner, found.default, (*seen, (owner, attribute)))
    declared = unit(found.type)
    if measured is not None and measured != declared:
        raise CannotEvaluate(f"{owner}.{attribute} is declared as {found.type}, but its value is {measured}")
    if isinstance(result, bool) != (declared == "Boolean"):
        raise CannotEvaluate(f"{owner}.{attribute} is declared as {found.type}, and its value does not fit")
    if found.type == "Integer" and result != int(result):
        raise CannotEvaluate(f"{owner}.{attribute} is declared as Integer, but its value is {result}")
    return result, declared


def value(model: Model, owner: str, attribute: str):
    return typed_value(model, owner, attribute)[0]


def evaluate(model: Model, owner: str, expression: str):
    return typed(model, owner, expression)[0]


def holds(model: Model, owner: str, constraint: str) -> bool:
    """The result of a constraint, which must be true or false."""
    result = evaluate(model, owner, constraint)
    if not isinstance(result, bool):
        raise CannotEvaluate(f"the constraint '{constraint}' is not true or false")
    return result


def typed(model: Model, owner: str, expression: str, seen: tuple = ()):
    """Evaluate an expression in the context of a type. Returns the value and its unit."""

    def same(a, b, what: str):
        if None not in (a, b) and a != b:
            raise CannotEvaluate(f"'{expression}' {what} {a} and {b}")
        return a if a is not None else b

    def boolean(node):
        result, kind = walk(node)
        if kind != "Boolean":
            raise CannotEvaluate(f"'{expression}' uses and, or or not on a value that is not Boolean")
        return result

    def walk(node):
        result, kind = step(node)
        if isinstance(result, float) and not math.isfinite(result):
            raise CannotEvaluate(f"'{expression}' of {owner} is not a finite number")
        return result, kind

    def step(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value, None
        if isinstance(node, ast.BinOp) and type(node.op) in ARITHMETIC:
            (a, x), (b, y) = walk(node.left), walk(node.right)
            if "Boolean" in (x, y):
                raise CannotEvaluate(f"'{expression}' does arithmetic on a Boolean")
            if isinstance(node.op, (ast.Add, ast.Sub)):
                kind = same(x, y, "adds or subtracts")
            elif isinstance(node.op, ast.Mult):
                if x not in (None, "Ratio") and y not in (None, "Ratio"):
                    raise CannotEvaluate(f"'{expression}' multiplies {x} and {y}")
                kind = y if x in (None, "Ratio") and y is not None else x
            else:
                if y not in (None, "Ratio") and x != y:
                    raise CannotEvaluate(f"'{expression}' divides {x or 'a number'} by {y}")
                kind = None if x == y else x
            return ARITHMETIC[type(node.op)](a, b), kind
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not boolean(node.operand), "Boolean"
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            result, kind = walk(node.operand)
            if kind == "Boolean":
                raise CannotEvaluate(f"'{expression}' does arithmetic on a Boolean")
            return -result, kind
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
            return walk(ast.BinOp(ast.Constant(0), ast.Add(), node.operand))
        if isinstance(node, ast.BoolOp):
            values = [boolean(v) for v in node.values]
            return (all(values) if isinstance(node.op, ast.And) else any(values)), "Boolean"
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in COMPARE:
            (a, x), (b, y) = walk(node.left), walk(node.comparators[0])
            same(x, y, "compares")
            if (x == "Boolean") != (y == "Boolean"):
                raise CannotEvaluate(f"'{expression}' compares a Boolean with a number")
            return COMPARE[type(node.ops[0])](a, b), "Boolean"
        if isinstance(node, ast.Name) and node.id in ("true", "false"):
            return node.id == "true", "Boolean"
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "sum_parts":
            return sum_parts(node.args[0].id)
        path, rest = [], node
        while isinstance(rest, ast.Attribute):
            path.insert(0, rest.attr)
            rest = rest.value
        if isinstance(rest, ast.Name):
            path.insert(0, rest.id)
            current = owner
            for role in path[:-1]:
                parts = model.parts(current)
                if role not in parts:
                    raise CannotEvaluate(f"{current} has no part {role}")
                current = parts[role]
            return typed_value(model, current, path[-1], seen)
        raise CannotEvaluate(f"cannot evaluate '{expression}'")

    def sum_parts(attribute: str):
        total, kind = 0, None
        for part, count in model.component_parts(owner):
            if count is None:
                raise CannotEvaluate(f"{owner} has no fixed number of {part}, so nothing can add up its parts")
            result, x = typed_value(model, part, attribute, seen)
            total, kind = total + count * result, same(kind, x, "adds or subtracts")
        return total, kind

    try:
        result, kind = walk(parse(expression))
    except (ArithmeticError, RecursionError) as problem:
        raise CannotEvaluate(f"'{expression}' of {owner}: {problem}") from None
    return result, kind


def show(result) -> str:
    if isinstance(result, bool):
        return str(result).lower()
    return f"{result:.4g}"
