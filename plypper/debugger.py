"""Suspend the Clipper runtime at executable source positions."""

from dataclasses import dataclass
from itertools import count
import json
import os
from pathlib import Path
from threading import Condition, Event

from .classy import ClassDefinition, ClassInstance, UnknownMessage, variable_slot, variable_storage


class DebugStopped(Exception):
    """The debug client ended the run."""


def source_key(path):
    return os.path.normcase(str(Path(path).resolve()))


@dataclass
class Frame:
    id: int
    code: list
    name: str
    locals: dict
    locations: dict
    location: tuple[str, int] | None = None


@dataclass(frozen=True)
class InspectionMessage:
    receiver: object
    declaration: ClassDefinition
    name: str


class Debugger:
    def __init__(self, program, on_stop, *, stop_on_entry=False, enabled=True):
        self.sources = {id(routine["code"]): routine["debug"] for routine in program["routines"].values()
                        if "debug" in routine}
        self.executable = {}
        for source in self.sources.values():
            source["locations"] = {int(pc): (path, line) for pc, (path, line) in source["locations"].items()}
            for path, line in source["locations"].values():
                self.executable.setdefault(source_key(path), set()).add(line)
        self.breakpoints = {}
        self.on_stop = on_stop
        self.enabled = enabled
        self.condition = Condition()
        self.closed = Event()
        self.frames = []
        self.ids = count(1)
        self.references = {}
        self.inspect_message = None
        self.paused = False
        self.pause_requested = False
        self.step = "entry" if stop_on_entry and enabled else None
        self.depth = 0

    def enter(self, code, locals_):
        source = self.sources.get(id(code))
        if source is None:
            return None
        frame = Frame(next(self.ids), code, source["name"], locals_, source["locations"])
        self.frames.append(frame)
        return frame

    def leave(self, frame):
        if frame is not None:
            self.frames.pop()

    def instruction(self, code, pc):
        if self.closed.is_set():
            raise DebugStopped
        if not self.enabled or not self.frames or self.frames[-1].code is not code:
            return
        frame = self.frames[-1]
        location = frame.locations.get(pc)
        if location is None:
            return
        frame.location = location
        path, line = location
        with self.condition:
            depth = len(self.frames)
            if line in self.breakpoints.get(os.path.normcase(path), ()):
                self.suspend("breakpoint")
            elif self.pause_requested:
                self.suspend("pause")
            elif self.step == "entry":
                self.suspend("entry")
            elif (self.step == "stepIn" or (self.step == "next" and depth <= self.depth)
                  or (self.step == "stepOut" and depth < self.depth)):
                self.suspend("step")

    def suspend(self, reason):
        self.step = None
        self.pause_requested = False
        self.paused = True
        self.references.clear()
        self.on_stop(reason)
        self.condition.wait_for(lambda: not self.paused or self.closed.is_set())
        if self.closed.is_set():
            raise DebugStopped

    def check_waiting(self):
        with self.condition:
            if self.pause_requested and self.frames and self.frames[-1].location:
                self.suspend("pause")

    def request_pause(self):
        with self.condition:
            if not self.paused and self.enabled:
                self.pause_requested = True

    def resume(self, command):
        with self.condition:
            self.step = command if command != "continue" else None
            self.depth = len(self.frames)
            self.paused = False
            self.condition.notify_all()

    def stop(self):
        with self.condition:
            self.closed.set()
            self.condition.notify_all()

    def set_breakpoints(self, path, points):
        key = source_key(path)
        valid = self.executable.get(key, ())
        breakpoints = []
        for point in points:
            line = point["line"]
            if any(point.get(option) for option in ("condition", "hitCondition", "logMessage")):
                breakpoints.append({"verified": False, "line": line, "message": "Only line breakpoints are supported."})
            elif line not in valid:
                breakpoints.append({"verified": False, "line": line, "message": "No executable statement on this line."})
            else:
                breakpoints.append({"verified": True, "line": line})
        with self.condition:
            self.breakpoints[key] = {point["line"] for point in breakpoints if point["verified"]}
        return breakpoints

    def stack_trace(self, start, levels):
        with self.condition:
            if not self.paused:
                return {"stackFrames": [], "totalFrames": 0}
            frames = [frame for frame in reversed(self.frames) if frame.location]
            return {
                "totalFrames": len(frames),
                "stackFrames": [self.stack_frame(frame) for frame in frames[start:start + levels if levels else None]],
            }

    @staticmethod
    def stack_frame(frame):
        path, line = frame.location
        return {"id": frame.id, "name": frame.name, "source": {"path": path, "name": Path(path).name},
                "line": line, "column": 1}

    def scopes(self, frame_id):
        with self.condition:
            if not self.paused:
                return []
            for frame in self.frames:
                if frame.id == frame_id:
                    values = [(name, cell.value) for name, cell in sorted(frame.locals.items()) if not name.startswith("@")]
                    return [{"name": "Locals", "presentationHint": "locals", "variablesReference": self.reference(values),
                             "expensive": False}]
            return []

    def variables(self, reference, start, limit):
        with self.condition:
            if not self.paused:
                return []
            values = self.references.get(reference, ())
            return [self.variable(name, value) for name, value in values[start:start + limit if limit else None]]

    def reference(self, children):
        ref = next(self.ids)
        self.references[ref] = children
        return ref

    def class_children(self, value):
        is_class = isinstance(value, ClassDefinition)
        lineage = value.lineage() if is_class else value.definition.lineage()
        contexts = [(owner, owner.class_fields, owner.class_methods) if is_class else
                    (owner, owner.fields, owner.methods) for owner in lineage]
        if is_class and value.metaclass is not None:
            contexts.extend((owner, owner.fields, owner.methods) for owner in value.metaclass.lineage())
        children = {}
        for owner, fields, methods in contexts:
            for name, spec in fields.items():
                if isinstance(spec, list) and len(spec) > 3 and spec[3]:
                    continue
                label = f"{owner.name}:{name}" if name in children else name
                children[label] = variable_storage(value, owner, name)[variable_slot(value, owner, name)]
            for name, entry in methods.items():
                if len(entry) > 2 and entry[2]:
                    label = f"{owner.name}:{name}" if name in children else name
                    children[label] = InspectionMessage(value, owner, name)
        return list(children.items())

    def variable(self, name, value):
        children = None
        if isinstance(value, InspectionMessage):
            try:
                value = self.inspect_message(value.receiver, value.declaration, value.name)
            except Exception as error:
                return {"name": name, "value": f"<{str(error) or 'Evaluation stopped'}>",
                        "type": "Error", "variablesReference": 0}
        if value is None:
            text, kind = "NIL", "NIL"
        elif type(value) is bool:
            text, kind = (".T." if value else ".F."), "Logical"
        elif isinstance(value, str):
            text, kind = json.dumps(value, ensure_ascii=False), "Character"
        elif isinstance(value, list):
            text, kind = f"Array({len(value)})", "Array"
            children = [(f"[{index}]", item) for index, item in enumerate(value, 1)]
        elif isinstance(value, (ClassInstance, ClassDefinition)):
            text = value.name if isinstance(value, ClassDefinition) else value.definition.name
            kind = "Class" if isinstance(value, ClassDefinition) else "Object"
            if self.inspect_message is not None and isinstance(value, ClassInstance):
                try:
                    declaration, _, routine, _ = value.definition.resolve("ASSTRING")
                    if routine is not None:
                        result = self.inspect_message(value, declaration, "ASSTRING")
                        if isinstance(result, str):
                            text = result
                except (UnknownMessage, ValueError):
                    pass
            children = self.class_children(value)
        else:
            kind = type(value).__name__
            text = str(value)
        return {"name": name, "value": text, "type": kind,
                "variablesReference": self.reference(children) if children else 0}
