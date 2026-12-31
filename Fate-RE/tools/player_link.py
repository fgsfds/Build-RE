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
