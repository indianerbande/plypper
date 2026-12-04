"""Class construction and message dispatch for the SuperClass header API."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SuperMethod:
    block: object
    visibility: str


@dataclass(eq=False)
class SuperClass:
    name: str
    handle: int = 0
    fields: dict = field(default_factory=dict)
    methods: dict = field(default_factory=dict)
    message_names: dict = field(default_factory=dict)
    setter_names: dict = field(default_factory=dict)
    field_visibility: str = "E"
    method_visibility: str = "E"


class SuperObject:
    def __init__(self, definition):
        self.definition = definition
        self.values = dict.fromkeys(definition.fields)

    def __len__(self):
        return len(self.values)

    def __getitem__(self, offset):
        return self.values[tuple(self.values)[offset]]

    def __setitem__(self, offset, value):
        self.values[tuple(self.values)[offset]] = value

    def __bool__(self):
        return True


@dataclass(frozen=True)
class SuperBlock:
    method: SuperMethod


class SuperClasses:
    def __init__(self, evaluate):
        self.evaluate = evaluate
        self.building = []
        self.definitions = {}
        self.handles = {}
        self.receivers = []

    @property
    def current(self):
        if not self.building:
            raise ValueError("No SuperClass definition in progress")
        return self.building[-1]

    def begin(self, name):
        self.building.append(SuperClass(name.upper()))

    def finish(self, name):
        definition = self.current
        if definition.name != name.upper():
            raise ValueError(f"SuperClass definition mismatch: {name}")
        self.building.pop()
        # Clipper's Error class occupies handle 1.
        definition.handle = len(self.handles) + 2
        self.handles[definition.handle] = definition
        self.definitions[definition.name] = definition
        return definition.handle

    def field_visibility(self, visibility):
        self.current.field_visibility = visibility.upper()

    def method_visibility(self, visibility):
        self.current.method_visibility = visibility.upper()

    def add_field(self, name):
        definition = self.current
        definition.fields[name.upper()] = definition.field_visibility

    def add_method(self, name, block):
        definition = self.current
        definition.methods[name.upper()] = SuperMethod(block, definition.method_visibility)

    def inherit(self, parent):
        if not isinstance(parent, SuperObject):
            raise ValueError("CHYINHERIT expects a SuperClass instance")
        definition = self.current
        ancestor = parent.definition
        definition.fields.update(ancestor.fields)
        definition.methods.update(ancestor.methods)

    def rename_field(self, source, destination):
        fields = self.current.fields
        fields[destination.upper()] = fields.pop(source.upper())

    def rename_method(self, source, destination):
        methods = self.current.methods
        methods[destination.upper()] = methods.pop(source.upper())

    def delete_field(self, name):
        self.current.fields.pop(name.upper(), None)

    def delete_method(self, name):
        self.current.methods.pop(name.upper(), None)

    def super_block(self, class_name, message):
        definition = self.definitions.get(class_name.upper())
        if definition is not None:
            method = definition.methods.get(message.upper())
            if method is not None:
                return SuperBlock(method)

    def inside_method(self, instance):
        return bool(self.receivers) and instance.definition is self.receivers[-1].definition

    def call_method(self, instance, method, args):
        self.receivers.append(instance)
        try:
            if callable(method.block):
                return method.block(instance, *args)
            return self.evaluate(method.block, instance, *args)
        finally:
            self.receivers.pop()

    def clone(self, instance):
        if not isinstance(instance, SuperObject):
            raise ValueError("OCLONE expects a SuperClass instance")
        clone = SuperObject(instance.definition)
        clone.values = instance.values.copy()
        return clone

    def new_object(self, handle):
        definition = self.handles.get(handle)
        if definition is None:
            raise ValueError("NEWOBJECT expects a SuperClass handle")
        return SuperObject(definition)


SUPERCLASS_FUNCTIONS = {
    "CHYCLASSDEF": SuperClasses.begin,
    "CHYCLASSDE": SuperClasses.begin,
    "NEWCLASSDEF": SuperClasses.finish,
    "NEWCLASSDE": SuperClasses.finish,
    "NEWOBJECT": SuperClasses.new_object,
    "OCLONE": SuperClasses.clone,
    "CHYVARTYPE": SuperClasses.field_visibility,
    "CHYMESSTYPE": SuperClasses.method_visibility,
    "CHYMESSTYP": SuperClasses.method_visibility,
    "CHYINSTNAME": SuperClasses.add_field,
    "CHYINSTNAM": SuperClasses.add_field,
    "CHYMETHOD": SuperClasses.add_method,
    "CHYINHERIT": SuperClasses.inherit,
    "CHYRENAMEINST": SuperClasses.rename_field,
    "CHYRENAMEI": SuperClasses.rename_field,
    "CHYRENAMEMETH": SuperClasses.rename_method,
    "CHYRENAMEM": SuperClasses.rename_method,
    "CHYDELETEINST": SuperClasses.delete_field,
    "CHYDELETEI": SuperClasses.delete_field,
    "CHYDELETEMETH": SuperClasses.delete_method,
    "CHYDELETEM": SuperClasses.delete_method,
}
