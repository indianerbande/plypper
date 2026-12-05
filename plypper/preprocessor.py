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
END_TEXT = re.compile(r"^\s*ENDTEXT\s*(?://.*|&&.*)?$", re.IGNORECASE)


def literal_set_path(items):
    head = tuple(item.value for item in items[:3])
    return (head == ("SET", "PATH", "TO") and len(items) > 3
            and items[3].value != "(" and items[3].kind != "string")


def spell(token):
    return token.spelling or token.value


def source_text(tokens):
    parts = [spell(tokens[0])]
    for previous, token in zip(tokens, tokens[1:]):
        gap = token.column - previous.column - len(spell(previous))
        parts.append(" " * gap if gap >= 0 and previous.spelling and token.spelling else " ")
        parts.append(spell(token))
    return "".join(parts)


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


def expression_ends(items, start, *, allow_list=False):
    atoms = {"name", "string", "integer", "decimal", "logical"}
    for end in delimiters_end(items, start):
        previous = items[end - 1]
        if not allow_list and previous.value == ",":
            return
        yield end
        if end == len(items):
            return
        if items[end].kind in atoms and (previous.kind in atoms or previous.value in DELIMITERS.values()):
            return


def repeated_expressions(items, start):
    values = []
    while ends := list(expression_ends(items, start)):
        end = ends[-1]
        values.append(items[start:end])
        yield end, Repeated(tuple(values))
        if end == len(items) or items[end].value != ",":
            break
        start = end + 1


def smart_strings(items):
    start = 0
    for end in delimiters_end(items, 0):
        if items[end - 1].value == ",":
            yield from smart_string(items[start:end - 1])
            yield items[end - 1]
            start = end
    yield from smart_string(items[start:])


def smart_string(items):
    if not items:
        return
    if items[0].value == "(" or items[0].kind == "string":
        yield from items
        return
    if items[0].value == "&" and len(items) > 1:
        source = items[1:]
        if (len(source) == 1 and source[0].kind == "name"
                or source[0].value == "(" and next(delimiters_end(source, 0), 0) == len(source)):
            # In a file-name argument the macro supplies the name, including an optional extension.
            yield Token("name", "RTRIM")
            yield Token("symbol", "(")
            yield from source
            yield Token("symbol", ")")
            return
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


@dataclass(frozen=True)
class Repeated:
    values: tuple

    def tokens(self):
        for index, value in enumerate(self.values):
            if index:
                yield Token("symbol", ",")
            yield from value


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
                matches = self.capture_options(head, items, index)
                for end, value in matches if full else reversed(matches):
                    if head.name not in captured or captured[head.name] == value:
                        yield from advance(tail, end, {**captured, head.name: value})
            elif index < len(items) and self.accepts(head, items[index]):
                yield from advance(tail, index + 1, captured)

        return next(advance(self.pattern, start, {}), None)

    def capture_options(self, marker, items, start):
        if marker.choices:
            matches = []
            for choice in marker.choices:
                end = start + len(choice)
                given = items[start:end]
                if len(given) == len(choice) and all(self.accepts(part, item) for part, item in zip(choice, given)):
                    matches.append((end, given))
            return matches
        if marker.mode == "wild":
            return [(len(items), items[start:])] if start < len(items) else []
        if marker.mode == "repeat":
            return list(repeated_expressions(items, start))
        return [(end, items[start:end])
                for end in expression_ends(items, start, allow_list=marker.mode == "list")]

    def substitute(self, captured):
        def markers(items):
            for item in items:
                if isinstance(item, Optional):
                    yield from markers(item.items)
                elif isinstance(item, Marker):
                    yield item.name

        def render(items, captures):
            for item in items:
                if isinstance(item, Optional):
                    names = set(markers(item.items))
                    if names <= captures.keys():
                        repeated = {name: captures[name].values for name in names
                                    if isinstance(captures[name], Repeated)}
                        if repeated:
                            for values in zip(*repeated.values()):
                                yield from render(item.items, captures | dict(zip(repeated, values)))
                        else:
                            yield from render(item.items, captures)
                elif isinstance(item, Marker):
                    value = captures.get(item.name, [])
                    if isinstance(value, Repeated):
                        value = list(value.tokens())
                    if item.mode == "present":
                        yield Token("logical", ".T." if value else ".F.")
                    elif item.mode == "block":
                        if not value:
                            continue
                        if (tuple(token.value for token in value[:2]) == ("{", "|")
                                and next(delimiters_end(value, 0), 0) == len(value)):
                            yield from value
                        else:
                            yield from (Token("symbol", part) for part in ("{", "|", "|"))
                            yield from value
                            yield Token("symbol", "}")
                    elif item.mode == "smart":
                        yield from smart_strings(value)
                    elif item.mode == "quote" and value:
                        text = source_text(value)
                        yield Token("string", f'"{text}"')
                    elif item.mode == "dump":
                        text = " ".join(map(spell, value))
                        quote = "'" if '"' in text else '"'
                        yield Token("string", f"{quote}{text}{quote}")
                    else:
                        yield from value
                else:
                    yield item

        return list(render(self.replacement, captured))


class Preprocessor:
    def __init__(self, include_dirs):
        self.include_dirs = include_dirs
        self.macros = {}
        self.commands = []
        self.translations = []
        self.active = set()
        self.class_header = None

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
            lines = enumerate(zip(source.splitlines(), text.splitlines()), 1)
            for number, (original, line) in lines:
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
                if not continued or items or original.strip():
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
                        yield from self.include(tokens)
                    else:
                        self.directive(name, tokens)
                else:
                    for statement in self.statements(items, start):
                        if statement.items and statement.items[0].value == "TEXT" and (
                            len(statement.items) == 1 or statement.items[1].value == "TO"
                        ):
                            body = []
                            for _, (original, _) in lines:
                                if END_TEXT.fullmatch(original):
                                    break
                                body.append(original)
                            else:
                                raise CompileError(start, "TEXT without ENDTEXT")
                            statement.items.append(Token("text", "".join("\r\n" + line for line in body)))
                        yield statement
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
        elif name in ("COMMAND", "XCOMMAND", "TRANS", "XTRANS", "TRANSLATE", "XTRANSLATE"):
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
            next_tokens = tokens.items[tokens.offset:tokens.offset + 2]
            if (len(next_tokens) == 2 and next_tokens[0].value == "\\"
                    and next_tokens[1].value in ("<", ">", "[", "]", "#", "\\")):
                tokens.take()
                parts.append(tokens.peek())
                tokens.take()
            elif tokens.accept("["):
                optional = self.rule_parts(tokens, "]", pattern)
                if (pattern and len(optional) == 2 and optional[0] == Token("symbol", ",")
                        and isinstance(optional[1], Marker) and not optional[1].mode and not optional[1].choices):
                    optional = optional[0], Marker(optional[1].name, "repeat")
                parts.append(Optional(optional))
            elif (not pattern
                  and [token.value for token in tokens.items[tokens.offset:tokens.offset + 2]] == ["#", "<"]):
                tokens.take()
                tokens.take()
                parts.append(Marker(tokens.take("name"), "dump"))
                tokens.expect(">")
            elif tokens.peek().value == "<":
                index = tokens.offset
                tokens.take()
                if pattern:
                    wildcard = tokens.accept("*")
                    extended = not wildcard and tokens.accept("(")
                    name = tokens.take("name")
                    if extended:
                        tokens.expect(")")
                        tokens.expect(">")
                        parts.append(Marker(name))
                        continue
                    if wildcard:
                        tokens.expect("*")
                        tokens.expect(">")
                        parts.append(Marker(name, "wild"))
                        continue
                    choices = []
                    mode = ""
                    if tokens.accept(":"):
                        while True:
                            choice = []
                            while tokens.peek().kind != "end" and tokens.peek().value not in (">", ","):
                                choice.append(tokens.peek())
                                tokens.take()
                            if not choice:
                                raise CompileError(tokens.location)
                            choices.append(tuple(choice))
                            if not tokens.accept(","):
                                break
                    elif tokens.accept(","):
                        mode = "list"
                        for _ in range(3):
                            tokens.expect(".")
                    tokens.expect(">")
                    parts.append(Marker(name, mode, tuple(choices)))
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
            if any(token.value == ";" for token in items) and not literal_set_path(items):
                return items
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
        tokens = Tokens(items, location)
        if tokens.accept("#"):
            self.directive(tokens.take("name"), tokens)
            return
        expanded = self.expand(items, location)
        if any(token.value == ";" for token in expanded) and not literal_set_path(expanded):
            yield from self.statements(expanded, location, depth + 1)
        elif expanded:
            yield Tokens(expanded, location)

    def include(self, tokens):
        location = tokens.location
        argument = Tokens(self.expand(tokens.items[tokens.offset:], location), location)
        name = argument.take("string")[1:-1]
        argument.finish()
        header = Path(name.replace("\\", "/")).name.upper()
        if header in {"CLASS(Y).CH", "SUPERCLS.CH"}:
            if self.class_header not in (None, header):
                raise CompileError(location, "Choose either SUPERCLS.CH or CLASS(Y).CH in one module", "R2001")
            self.class_header = header
        yield from self.read(self.find_include(name, location))

    def find_include(self, name, location):
        relative = Path(name.replace("\\", "/"))
        name_upper = relative.as_posix().upper()
        if name_upper in ("CLASS(Y).CH", "CSYMULTI.CH"):
            return STANDARD_HEADER.with_name(name_upper)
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
