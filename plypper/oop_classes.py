"""Register native OOP.LIB classes in the same registry as SuperClass PRGs."""

from functools import partial


def new_instance(vm, name, fields, methods, *, readonly=(), protected=()):
    registry = vm.superclasses
    definition = registry.definitions.get(name)
    if definition is None:
        registry.begin(name)
        for visibility, names in (("E", fields), ("R", readonly), ("P", protected)):
            registry.field_visibility(visibility)
            for field in names.split() if isinstance(names, str) else names:
                registry.add_field(field)
        for message, function in methods.items():
            registry.add_method(message, partial(function, vm))
        handle = registry.finish(name)
        definition = registry.handles[handle]
        # Clipper's linker retains ten characters of each public symbol.
        definition.message_names = {key[:10]: key for key in (*definition.fields, *definition.methods)}
        if vm.library_profile == "rcoop":
            # The assignment message starts with an underscore, leaving nine
            # characters for the field name. The last registered setter wins.
            definition.setter_names = {key[:9]: key for key in definition.fields}
    return registry.new_object(definition.handle)
