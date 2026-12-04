"""Clipper source locations, tokens, and diagnostics."""

from dataclasses import dataclass, field
from pathlib import Path
import re


@dataclass(frozen=True)
class Location:
    path: Path
    line: int


@dataclass(frozen=True)
class Diagnostic:
    location: Location
    severity: str
    code: str
    message: str

    def render(self):
        label = f"{self.location.path.name.upper()}({self.location.line})"
        padding = " " * (4 - (len(label) + 1) % 4)
        return f"{label}{padding}{self.severity} {self.code}  {self.message}"


class CompileError(Exception):
    def __init__(self, location, message=None, code="C2002"):
        if message is None:
            message = "Incomplete statement or unbalanced delimiters"
        self.diagnostic = Diagnostic(location, "Error", code, message)
        super().__init__(self.diagnostic.render())


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    spelling: str = field(default="", compare=False)
    column: int = field(default=0, compare=False)


LEXEME = re.compile(
    r"""(?P<space>[ \t]+)|(?P<comment>//.*|&&.*)|"""
    r"""(?P<string>"[^"]*"|'[^']*')|(?P<decimal>[0-9]+\.[0-9]+|\.[0-9]+)|(?P<integer>[0-9]+)|"""
    r"""(?P<logical>\.[TFYN]\.)|(?P<operator>\.(?:AND|OR|NOT)\.)|(?P<name>[A-Z_][A-Z_0-9]*)|"""
    r"""(?P<symbol>:=|==|=>|=<|>=|<=|<>|!=|->|\?\?|\*\*=|\*\*|\+\+|--|[+*/%^\-]=|[(),{}\[\]|+<>!\-#@:;.=*/%^$?&\\])""",
    re.IGNORECASE | re.ASCII,
)


def tokenize(text, location, *, asterisk_comment=True):
    if asterisk_comment and (text.lstrip().startswith("*") or re.match(r"^\s*NOTE(?:\s|$)", text, re.IGNORECASE)):
        return []

    tokens = []
    offset = 0
    while offset < len(text):
        match = LEXEME.match(text, offset)
        if match is None:
            if text[offset] in ('"', "'"):
                raise CompileError(location)
            raise CompileError(
                location,
                f"Statement not recognized, match failed at: '{text[offset]}'",
                "C2005",
            )
        kind = match.lastgroup
        value = match.group()
        if kind == "comment":
            break
        if kind != "space":
            canonical = value.upper() if kind in ("name", "logical", "operator") else value
            tokens.append(Token(kind, canonical, value, offset))
        offset = match.end()
    return tokens


class Tokens:
    def __init__(self, items, location):
        self.items = items
        self.location = location
        self.offset = 0

    def peek(self):
        if self.offset < len(self.items):
            return self.items[self.offset]
        return Token("end", "")

    def take(self, kind=None, *, preserve_case=False):
        token = self.peek()
        if token.kind == "end" or (kind is not None and token.kind != kind):
            raise CompileError(self.location)
        self.offset += 1
        return token.spelling if preserve_case and token.spelling else token.value

    def accept(self, value):
        if self.peek().value == value:
            self.offset += 1
            return True
        return False

    def expect(self, value):
        if not self.accept(value):
            raise CompileError(self.location)

    def finish(self):
        if self.peek().kind != "end":
            raise CompileError(self.location)

    def names(self, end, *, preserve_case=False):
        names = []
        if not self.accept(end):
            names.append(self.take("name", preserve_case=preserve_case))
            while self.accept(","):
                names.append(self.take("name", preserve_case=preserve_case))
            self.expect(end)
        if len(set(names)) != len(names):
            raise CompileError(self.location, "Duplicate parameter name", "R2001")
        return names
