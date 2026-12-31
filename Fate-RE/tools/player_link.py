"""Validate the player trial's BSS and common stack with independent layout checks."""
from struct import unpack_from


def check_storage(symbols, split, size, models):
    # WASM encodes offsets into each contribution in 16 bits. A correct
    # overall size alone does not exclude wrapped public addresses.
    if (split != 0x2c500 or size != 0x77500 or len(symbols) != 51 or symbols['_randomseed'] != 0 or
            symbols['_activation_sprites'] != 0x500 or
            split != symbols['_activation_sprites'] + 4096 * 44 or
            symbols['_activation_sectors'] != split or
            symbols['_walls_and_sine'] != split + 1024 * 40 or
            symbols['_activation_walls'] != symbols['_walls_and_sine'] + 2048 * 2 or
            symbols['_activation_walls'] + 8192 * 32 != size):
        raise ValueError('Wrapped or overlapping board arrays')
    demo = {}
    for group in models:
        for name, address in group.items():
            if demo.setdefault(name, address) != address:
                raise ValueError(f'Inconsistent demo field {name}')
    if set(demo) != set(symbols) - {'_randomseed'} or len(set(demo.values())) != 48:
        raise ValueError('Missing player globals')
    # The activation latch doubles as the previous button word, and both
    # views of the player mode refer to a single byte per player.
    for a in demo:
        for b in demo:
            if (demo[a] == demo[b]) != (symbols[a] == symbols[b]):
                raise ValueError(f'Changed alias {a} and {b}')


def check_bridge(code, entry, targets):
    """The first return overwrites the old event. Push its saved value before use."""
    body = code[entry:entry+38]
    if (len(body) != 38 or body[:6] != bytes.fromhex('55 57 56 53 52 e8') or
            body[10:18] != bytes.fromhex('ff 74 24 04 83 ec 08 e8') or
            body[22:26] != bytes.fromhex('83 ec 08 e8') or
            body[30:38] != bytes.fromhex('83 c4 18 5b 5e 5f 5d c3')):
        raise ValueError('Wrong player frame')
    for at, target in zip((6, 18, 26), targets, strict=True):
        if entry + at + 4 + unpack_from('<i', body, at)[0] != target:
            raise ValueError('Wrong player call')


def check_walk_frame(body, targets):
    """Check both stack paths, the early return and the four service boundaries."""
    if (len(body) != 91 or body[:10] != bytes.fromhex('53 51 52 56 57 55 83 ec 14 e8') or
            body[14:18] != bytes.fromhex('83 ec 04 e8') or
            body[22:42] != bytes.fromhex('eb 11 8b 04 24 89 44 24 10 0f bf c6 89 44 24 08 83 c4 04 e8') or
            body[46:50] != bytes.fromhex('83 c4 0c e8') or body[54:58] != bytes.fromhex('83 ec 18 e8') or
            body[62:77] != bytes.fromhex('eb 03 83 c4 04 83 c4 18 5d 5f 5e 5a 59 5b c3') or
            body[77:] != bytes.fromhex('cc c2 18 00 cc c2 10 00 cc c2 18 00 cc c3')):
        raise ValueError('Changed walk frame or service boundary')
    for at, target in zip((10, 18, 42, 50, 58), targets, strict=True):
        if at + 4 + unpack_from('<i', body, at)[0] != target:
            raise ValueError('Wrong walk frame call')
