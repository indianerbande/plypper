"""Recognize CDX filter expressions that can use attached tag keys."""

from pathlib import Path

from .syntax import CompileError, Location, tokenize


FILTER_LOCATION = Location(Path("<filter>"), 1)
COMPARISONS = {"=", "==", "<>", "#", "!=", "<", ">", "<=", "=<", ">=", "=>"}


def expression_tokens(text):
    tokens = tokenize(text, FILTER_LOCATION)
    keys = [(token.kind, token.value) for token in tokens]
    for i in range(len(keys) - 2, -1, -1):
        if keys[i:i + 2] == [("name", "FIELD"), ("symbol", "->")]:
            del keys[i:i + 2]
    return keys


def filter_optimization(text, indexes):
    if not text:
        return 0
    try:
        expressions = {tuple(expression_tokens(index.key.text)) for index in indexes
                       if not index.condition and not index.unique and not index.custom}
        tokens = expression_tokens(text)
    except CompileError:
        return 0
    return expression_optimization(tokens, expressions)


def top_level_operators(tokens):
    depth = 0
    for i, (_, value) in enumerate(tokens):
        if value in ("(", "["):
            depth += 1
        elif value in (")", "]"):
            depth -= 1
        elif not depth:
            yield i, value


def constant(tokens):
    if tokens and tokens[0] in (("symbol", "-"), ("symbol", "+")):
        return len(tokens) == 2 and tokens[1][0] in ("decimal", "integer")
    return len(tokens) == 1 and tokens[0][0] in ("string", "logical", "integer", "decimal")


def expression_optimization(tokens, expressions):
    operators = list(top_level_operators(tokens))
    for separator in (".OR.", ".AND."):
        branch = next((i for i, value in operators if value == separator), None)
        if branch is not None:
            levels = (expression_optimization(tokens[:branch], expressions),
                      expression_optimization(tokens[branch + 1:], expressions))
            if min(levels) == 2:
                return 2
            return int(separator == ".AND." and any(levels))
    if tokens[:1] == [("symbol", "(")] and tokens[-1:] == [("symbol", ")")] and not operators:
        return expression_optimization(tokens[1:-1], expressions)
    for i, value in operators:
        if value in COMPARISONS:
            left, right = tokens[:i], tokens[i + 1:]
            match = ((tuple(left) in expressions and constant(right))
                     or (tuple(right) in expressions and constant(left)))
            return 2 if match else 0
    return 0
