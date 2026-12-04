"""Adapt the archived DIOCLIP5 print object's PRow/PCol opcodes for Clipper 5.3."""

from hashlib import sha256

from .dio_exports import members, records


DIOPRINT_SHA256 = "63220a0f328b303847ad74d9383f73fbbf0c95b601e2b15c5dcd5a10ebe458c4"

# Offsets in the code segments, including the native entry stubs.
# Compared with the same expressions compiled by CA-Clipper 5.3.
SET_PRINT_SEGMENT = 16
HEADER_SEGMENT = 17
SAY_POSITIONS = (
    0x18C, 0x1C3, 0x1F4, 0x227, 0x257, 0x289, 0x2BA, 0x2EB, 0x31C,
    0x355, 0x393, 0x3FB, 0x419, 0x435, 0x451, 0x46D, 0x489, 0x4D5,
)


def write_compatible_print_object(archive, target):
    original = next((data for name, data in members(archive) if name == "DIOPRINT"), b"")
    if sha256(original).hexdigest() != DIOPRINT_SHA256:
        raise ValueError("DIOPRINT object differs from the WCL 3.0 DOS reference")
    # Old PRow = CC and PCol = CB. Clipper 5.3 uses CD and CC respectively.
    edits = {
        SET_PRINT_SEGMENT: {0x74: 0xCC, 0x7B: 0xCB, **{offset: 0xCC for offset in SAY_POSITIONS},
                            **{offset + 1: 0xCB for offset in SAY_POSITIONS}},
        HEADER_SEGMENT: dict.fromkeys((0xEE, 0x111, 0x14A), 0xCC),
    }
    compatible = bytearray(original)
    for kind, start, end in records(original):
        if kind != 0xA0 or original[start + 3] not in edits:
            continue
        pending = edits[original[start + 3]]
        origin = int.from_bytes(original[start + 4:start + 6], "little")
        payload = start + 6
        changed = False
        for offset, opcode in tuple(pending.items()):
            address = payload + offset - origin
            if payload <= address < end - 1:
                if original[address] != opcode:
                    raise ValueError("Unexpected printer opcode in DIOPRINT")
                compatible[address] = opcode + 1
                del pending[offset]
                changed = True
        if changed:
            compatible[end - 1] = -sum(compatible[start:end - 1]) % 256
    if any(edits.values()):
        raise ValueError("Missing printer opcodes in DIOPRINT")
    target.write_bytes(compatible)
