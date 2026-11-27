"""Clipper header directives and token-based command substitution."""

from dataclasses import dataclass
from pathlib import Path
import re

from .syntax import CompileError, Location, Token, Tokens, tokenize


STANDARD_HEADER = Path(__file__).with_name("include") / "STD.CH"
DELIMITERS = {"(": ")", "{": "}", "[": "]"}
CONDITIONAL = {"IFDEF", "IFNDEF", "ELSE", "ENDIF"}
DIRECTIVE = re.compile(r"^\s*#\s*(\w+)")
COMMENTS = re.compile(r""""[^"\n]*"|'[^'\n]*'|//[^\n]*|&&[^\n]*|/\*.*?\*/""", re.DOTALL)


def literal_set_path(items):
    head = tuple(item.value for item in items[:3])
    return (head == ("SET", "PATH", "TO") and len(items) > 3
            and items[3].value != "(" and items[3].kind != "string")


def spell(token):
    return token.spelling or token.value


def expansion_key(items):
    return tuple((item.kind, item.value, spell(item)) for item in items)


def delimiters_end(items, start):
    """Yield balanced, nonempty token ranges without crossing a closing token."""
    stack = []
    for index in range(start, len(items)):
        value = items[index].value
        if value in DELIMITERS:
            stack.append(DELIMITERS[value])
        elif value in DELIMITERS.values():
            if not stack or stack.pop() != value:
                return
        if not stack:
            yield index + 1


def smart_strings(items):
    start = 0
    for end in delimiters_end(items, 0):
        if items[end - 1].value == ",":
            yield from smart_string(items[start:end - 1])
            yield items[end - 1]
            start = end
    yield from smart_string(items[start:])


def smart_string(items):
    if items and (items[0].value == "(" or items[0].kind == "string"):
        yield from items
    elif items:
        text = "".join(map(spell, items))
        yield Token("string", f'"{text}"')


@dataclass(frozen=True)
class Marker:
    name: str
    mode: str = ""
    choices: tuple = ()


@dataclass(frozen=True)
class Optional:
    items: tuple


@dataclass
class Macro:
    parameters: list | None
    replacement: list


@dataclass
class Rule:
    pattern: tuple
    replacement: tuple
    exact: bool

    def accepts(self, pattern, item):
        if not self.exact and pattern.kind == item.kind == "name":
            return len(item.value) >= min(4, len(pattern.value)) and pattern.value.startswith(item.value)
        return pattern == item

    def match(self, items, start, full):
        def advance(pattern, index, captured):
            if not pattern:
                if not full or index == len(items):
                    yield index, captured
                return
            head, *tail = pattern
            if isinstance(head, Optional):
                yield from advance((*head.items, *tail), index, captured)
                yield from advance(tail, index, captured)
            elif isinstance(head, Marker):
                if head.choices:
                    ends = [index + 1] if index < len(items) and any(
                        self.accepts(choice, items[index]) for choice in head.choices
                    ) else []
                else:
                    ends = list(delimiters_end(items, index))
                for end in ends if full else reversed(ends):
                    value = items[index:end]
                    if head.name not in captured or captured[head.name] == value:
                        yield from advance(tail, end, {**captured, head.name: value})
            elif index < len(items) and self.accepts(head, items[index]):
                yield from advance(tail, index + 1, captured)

        return next(advance(self.pattern, start, {}), None)

    def substitute(self, captured):
        def markers(items):
            for item in items:
                if isinstance(item, Optional):
                    yield from markers(item.items)
                elif isinstance(item, Marker):
                    yield item.name

        def render(items):
            for item in items:
                if isinstance(item, Optional):
                    if all(name in captured for name in markers(item.items)):
                        yield from render(item.items)
                elif isinstance(item, Marker):
                    value = captured.get(item.name, [])
                    if item.mode == "present":
                        yield Token("logical", ".T." if value else ".F.")
                    elif item.mode == "block":
                        yield from (Token("symbol", part) for part in ("{", "|", "|"))
                        yield from value
                        yield Token("symbol", "}")
                    elif item.mode == "smart":
                        yield from smart_strings(value)
                    elif item.mode == "quote" and value:
                        text = " ".join(map(spell, value))
                        yield Token("string", f'"{text}"')
                    else:
                        yield from value
                else:
                    yield item

        return list(render(self.replacement))


class Preprocessor:
    def __init__(self, include_dirs):
        self.include_dirs = include_dirs
        self.macros = {}
        self.commands = []
        self.translations = []
        self.active = set()

    def read(self, path):
        path = path.resolve()
        self.active.add(path)
        try:
            source = path.read_bytes().partition(b"\x1a")[0].decode("cp437")
            text = COMMENTS.sub(
                lambda m: re.sub(r"[^\r\n]", " ", m[0]) if m[0].startswith("/*") else m[0],
                source,
            )
            branches = []
            continued = []
            lines = zip(source.splitlines(), text.splitlines())
            for number, (original, line) in enumerate(lines, 1):
                location = Location(path, number)
                enabled = not branches or branches[-1][0]
                directive = DIRECTIVE.match(line)
                name = directive[1].upper() if directive else ""
                if not enabled and name not in CONDITIONAL:
                    continue
                items = tokenize(line, location, asterisk_comment=not continued)
                if not items and not continued:
                    continue
                # An empty physical line ends a continuation. Clipper reports
                # comment-only lines at the comment, but blanks at the start.
                if not continued or (not items and original.strip()):
                    start = location
                continued.extend(items)
                if continued[-1].value == ";":
                    continued.pop()
                    continue
                items, continued = continued, []
                tokens = Tokens(items, start)
                if tokens.accept("#"):
                    name = tokens.take("name")
                    if name in CONDITIONAL:
                        self.condition(name, tokens, branches, enabled)
                    elif name == "INCLUDE":
                        include = self.expand(tokens.items[tokens.offset:], start)
                        argument = Tokens(include, start)
                        name = argument.take("string")[1:-1]
                        argument.finish()
                        yield from self.read(self.find_include(name, start))
                    else:
                        self.directive(name, tokens)
                else:
                    yield from self.statements(items, start)
            if continued or branches:
                raise CompileError(location if text else Location(path, 1))
        finally:
            self.active.remove(path)

    def condition(self, name, tokens, branches, enabled):
        if name in ("IFDEF", "IFNDEF"):
            found = tokens.take("name", preserve_case=True) in self.macros
            selected = found if name == "IFDEF" else not found
            branches.append([enabled and selected, enabled, False])
        elif not branches:
            raise CompileError(tokens.location)
        elif name == "ELSE":
            active, parent, alternate = branches[-1]
            if alternate:
                raise CompileError(tokens.location)
            branches[-1] = [parent and not active, parent, True]
        else:
            branches.pop()
        tokens.finish()

    def directive(self, name, tokens):
        if name == "DEFINE":
            identifier = tokens.peek()
            name = tokens.take("name", preserve_case=True)
            parameters = None
            following = tokens.peek()
            if following.value == "(" and following.column == identifier.column + len(identifier.value):
                tokens.take()
                parameters = tokens.names(")", preserve_case=True)
            self.macros[name] = Macro(parameters, tokens.items[tokens.offset:])
        elif name == "UNDEF":
            self.macros.pop(tokens.take("name", preserve_case=True), None)
            tokens.finish()
        elif name in ("COMMAND", "XCOMMAND", "TRANSLATE", "XTRANSLATE"):
            pattern = self.rule_parts(tokens, "=>", True)
            replacement = self.rule_parts(tokens, "", False)
            if not pattern:
                raise CompileError(tokens.location)
            rules = self.commands if name.endswith("COMMAND") else self.translations
            rules.append(Rule(pattern, replacement, name.startswith("X")))
        else:
            raise CompileError(tokens.location, f"Unsupported directive #{name}", "R2001")

    def rule_parts(self, tokens, stop, pattern):
        parts = []
        while tokens.peek().kind != "end" and tokens.peek().value != stop:
            if tokens.accept("["):
                parts.append(Optional(self.rule_parts(tokens, "]", pattern)))
            elif tokens.peek().value == "<":
                index = tokens.offset
                tokens.take()
                if pattern:
                    name = tokens.take("name")
                    choices = []
                    if tokens.accept(":"):
                        while True:
                            choices.append(tokens.peek())
                            tokens.take()
                            if not tokens.accept(","):
                                break
                    elif tokens.accept(","):
                        for _ in range(3):
                            tokens.expect(".")
                    tokens.expect(">")
                    parts.append(Marker(name, choices=tuple(choices)))
                else:
                    marker = self.result_marker(tokens)
                    if marker is None:
                        tokens.offset = index + 1
                        parts.append(Token("symbol", "<"))
                    else:
                        parts.append(marker)
            else:
                parts.append(tokens.peek())
                tokens.take()
        if stop:
            tokens.expect(stop)
        return tuple(parts)

    @staticmethod
    def result_marker(tokens):
        token = tokens.peek()
        if token.kind == "name":
            name = tokens.take()
            return Marker(name) if tokens.accept(">") else None
        if token.kind == "string":
            name = tokens.take()[1:-1].upper()
            return Marker(name, "quote") if tokens.accept(">") else None
        modes = {"(": (")", "smart"), "{": ("}", "block"), ".": (".", "present")}
        if token.value in modes:
            tokens.take()
            end, mode = modes[token.value]
            if tokens.peek().kind == "name":
                name = tokens.take()
                if tokens.accept(end) and tokens.accept(">"):
                    return Marker(name, mode)
        return None

    def substitute_macros(self, items):
        result = []
        index = 0
        while index < len(items):
            item = items[index]
            index += 1
            macro = self.macros.get(spell(item)) if item.kind == "name" else None
            if macro is None:
                result.append(item)
            elif macro.parameters is None:
                result.extend(macro.replacement)
            else:
                arguments = self.macro_arguments(items, index)
                if arguments is None or len(arguments[0]) != len(macro.parameters):
                    result.append(item)
                else:
                    values, index = arguments
                    bindings = dict(zip(macro.parameters, values))
                    for token in macro.replacement:
                        result.extend(bindings.get(spell(token), [token]))
        return result

    @staticmethod
    def macro_arguments(items, start):
        if start >= len(items) or items[start].value != "(":
            return None
        arguments = []
        position = start + 1
        ends = list(delimiters_end(items, position))
        for end in ends:
            if items[end - 1].value == ",":
                arguments.append(items[position:end - 1])
                position = end
        end = ends[-1] if ends else start + 1
        if end < len(items) and items[end].value == ")":
            if position != end or arguments:
                arguments.append(items[position:end])
            return arguments, end + 1
        return None

    def expand(self, items, location):
        seen = set()
        for _ in range(256):
            if len(items) > 16384:
                break
            key = expansion_key(items)
            if key in seen:
                break
            seen.add(key)
            revised = self.substitute_macros(items)
            if expansion_key(revised) != key:
                items = revised
                continue
            replacement = self.translate(items)
            if expansion_key(replacement) != key:
                items = replacement
                continue
            for rule in reversed(self.commands):
                match = rule.match(items, 0, full=True)
                if match:
                    replacement = rule.substitute(match[1])
                    break
            if expansion_key(replacement) == key:
                return items
            items = replacement
        raise CompileError(location, "Recursive or oversized preprocessor expansion", "R2001")

    def translate(self, items):
        for start in range(len(items)):
            for rule in reversed(self.translations):
                match = rule.match(items, start, full=False)
                if match:
                    end, captured = match
                    return items[:start] + rule.substitute(captured) + items[end:]
        return items

    def statements(self, items, location, depth=0):
        if depth > 64:
            raise CompileError(location, "Recursive command expansion", "R2001")
        start = 0
        for end, token in enumerate(items):
            if token.value == ";":
                if literal_set_path(items[start:]):
                    break
                if start < end:
                    yield from self.expand_statement(items[start:end], location, depth)
                start = end + 1
        if start < len(items):
            yield from self.expand_statement(items[start:], location, depth)

    def expand_statement(self, items, location, depth):
        expanded = self.expand(items, location)
        if any(token.value == ";" for token in expanded) and not literal_set_path(expanded):
            yield from self.statements(expanded, location, depth + 1)
        elif expanded:
            yield Tokens(expanded, location)

    def find_include(self, name, location):
        relative = Path(name.replace("\\", "/"))
        if relative.as_posix().casefold() == "class(y).ch":
            return STANDARD_HEADER.with_name("CLASS(Y).CH")
        for root in (location.path.parent, *self.include_dirs, STANDARD_HEADER.parent):
            path = root
            for part in relative.parts:
                candidate = path / part
                if not candidate.exists() and path.is_dir():
                    matches = [p for p in path.iterdir() if p.name.casefold() == part.casefold()]
                    if len(matches) > 1:
                        raise CompileError(location, f"Ambiguous include file: {name}", "R2001")
                    if matches:
                        candidate = matches[0]
                path = candidate
            if path.is_file():
                if path.resolve() in self.active:
                    raise CompileError(location, f"Recursive include: {name}", "R2001")
                return path
        raise CompileError(location, f"Cannot open include file: {name}", "R2001")
