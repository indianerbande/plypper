"""A DOS test launcher with separate stdout and stderr handles."""

import struct


def stderr_launcher(program, log):
    """Run a local EXE with handle 2 redirected and return its DOS exit status."""
    code = bytearray()
    labels = {}
    addresses = []
    branches = []

    def emit(hex_bytes):
        code.extend(bytes.fromhex(hex_bytes))

    def address(label, offset=0):
        addresses.append((len(code), label, offset))
        emit("00 00")

    def fail_if_carry():
        emit("72")
        branches.append(len(code))
        emit("00")

    # A COM program starts with the entire available DOS memory assigned to it.
    # Place its stack inside a 1 KiB block and release the rest for the child.
    emit("0E 1F 0E 07 BC 00 04 BB 40 00 B4 4A CD 21")
    fail_if_carry()

    emit("BA")                           # DS:DX -> stderr log filename
    address("log")
    emit("31 C9 B4 3C CD 21")            # Create/truncate DOS file
    fail_if_carry()
    emit("93 B9 02 00 B4 46 CD 21")      # Duplicate BX onto DOS handle 2
    fail_if_carry()
    emit("B4 3E CD 21")                  # Close the temporary handle

    emit("8C C8")                        # Use CS for EXEC's three far pointers
    for offset in (4, 8, 12):
        emit("A3")
        address("parameters", offset)
    emit("BA")
    address("program")
    emit("BB")
    address("parameters")
    emit("B8 00 4B CD 21")                # EXEC with the parent's environment
    fail_if_carry()
    emit("B4 4D CD 21 B4 4C CD 21")      # Retrieve and propagate the exit code
    labels["error"] = len(code)
    emit("B8 01 4C CD 21")

    labels["parameters"] = len(code)
    emit("00 00")                         # Inherit the environment
    address("tail")
    emit("00 00 5C 00 00 00 6C 00 00 00")
    labels["tail"] = len(code)
    emit("00 0D")                         # Empty DOS command line
    labels["program"] = len(code)
    code.extend(program.encode("ascii") + b"\0")
    labels["log"] = len(code)
    code.extend(log.encode("ascii") + b"\0")

    for position, label, offset in addresses:
        struct.pack_into("<H", code, position, 0x100 + labels[label] + offset)
    for position in branches:
        struct.pack_into("b", code, position, labels["error"] - position - 1)
    return bytes(code)
