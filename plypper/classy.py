"""Objects and message lookup for the supported Class(y) declarations."""

from dataclasses import dataclass


SCALAR_CLASSES = {
    "A": ("ARRAY", 4), "B": ("BLOCK", 6), "C": ("CHARACTER", 7), "D": ("DATE", 8),
    "L": ("LOGICAL", 10), "U": ("NIL", 11), "N": ("NUMERIC", 12),
}


class UnknownMessage(LookupError):
    pass


class ClassScopeError(UnknownMessage):
    def __init__(self, name, visibility):
        super().__init__(name)
        self.visibility = visibility


def superclass_order(parents):
    paths = [list(parent.lineage()) for parent in parents] + [list(parents)]
    while paths := [path for path in paths if path]:
        for path in paths:
            candidate = path[0]
            if all(candidate not in other[1:] for other in paths):
                yield candidate
                for other in paths:
                    if other[0] is candidate:
                        other.pop(0)
                break
        else:
            raise ValueError("Inconsistent Class(y) superclass order")


class ClassDefinition:
    def __init__(self, name, parents, fields, methods, class_fields=None, class_methods=None, metaclass=None,
                 *, handle=0):
        self.name = name
        self.handle = handle
        self.metaclass = metaclass
        self.parent = parents[0] if parents else None
        self.precedence = (self, *superclass_order(parents))
        self.fields = fields
        self.methods = methods
        self.class_fields = {} if class_fields is None else class_fields
        self.class_methods = {} if class_methods is None else class_methods
        self.values = {
            (owner, name): None
            for owner in self.lineage()
            for name in owner.class_fields
            if owner is self or not owner.is_shared(name)
        }
        if metaclass is not None:
            self.values.update(((owner, name), None) for owner in metaclass.lineage() for name in owner.fields)

    def is_shared(self, name):
        field = self.class_fields.get(name)
        return isinstance(field, list) and field[1]

    def lineage(self):
        return iter(self.precedence)

    def resolve(self, name, *, class_member=False):
        for definition in self.lineage():
            if class_member:
                fields, methods = definition.class_fields, definition.class_methods
            else:
                fields, methods = definition.fields, definition.methods
            if name in fields:
                field = fields[name]
                if isinstance(field, list):
                    return definition, field[0], None, len(field) > 2 and field[2]
                return definition, field, None, False
            if name in methods:
                routine, visibility = methods[name][:2]
                return definition, visibility, routine, False
        raise UnknownMessage(name)

    def resolve_class_member(self, name):
        try:
            return self.resolve(name, class_member=True)
        except UnknownMessage:
            if self.metaclass is None:
                raise
            return self.metaclass.resolve(name)

    def message_base(self, name, target, *, class_member):
        for base in self.precedence[1:]:
            if target is not None:
                if base.name.upper() == target:
                    return base
            else:
                fields, methods = (base.class_fields, base.class_methods) if class_member else (
                    base.fields, base.methods)
                if name in fields or name in methods:
                    return base
        raise UnknownMessage(name)


@dataclass(frozen=True, eq=False)
class ClassSymbol:
    name: str


class ClassInstance:
    def __init__(self, definition):
        self.definition = definition
        self.native = None
        self.values = {
            (owner, name): None
            for owner in definition.lineage()
            for name in owner.fields
        }


class SuperReceiver:
    def __init__(self, instance, definition):
        self.instance = instance
        self.definition = definition


def class_receiver(owner):
    if isinstance(owner, SuperReceiver):
        return owner.instance, owner.definition
    if isinstance(owner, ClassDefinition):
        return owner, owner
    return owner, owner.definition


def variable_storage(instance, declaring_class, name):
    if (isinstance(instance, ClassDefinition) and declaring_class in instance.lineage()
            and declaring_class.is_shared(name)):
        return declaring_class.values
    return instance.values


def variable_slot(instance, declaring_class, name):
    if isinstance(instance, ClassInstance):
        for owner in instance.definition.lineage():
            spec = owner.fields.get(name)
            if not isinstance(spec, list) or len(spec) <= 4 or not spec[4]:
                continue
            inherited = owner.precedence[1:]
            if declaring_class in inherited:
                return next((base, name) for base in inherited if name in base.fields)
    return declaring_class, name


def has_visibility(declaring_class, visibility, scope):
    return (visibility == "EXPORT" or scope is declaring_class
            or (visibility == "PROTECTED" and scope is not None and declaring_class in scope.lineage()))


def check_visibility(name, declaring_class, visibility, scope):
    if not has_visibility(declaring_class, visibility, scope):
        raise ClassScopeError(name, visibility)
