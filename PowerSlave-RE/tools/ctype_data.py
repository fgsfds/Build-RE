"""Watcom's default-locale character flags, derived from named ASCII classes."""
from hashlib import sha256

CONTROL, SPACE, PUNCTUATION, PRINTABLE = 0x01, 0x02, 0x04, 0x08
HEX_DIGIT, DIGIT, UPPER, LOWER = 0x10, 0x20, 0x40, 0x80
TABLE_SHA256 = "b82b50ac02333075690f9a8b85e8b817da47b71ca2b8dfb427e253dc9dc18523"


def classification(character):
    if type(character) is not int or not -1 <= character <= 255:
        raise ValueError("Character table index must be EOF or an unsigned byte")
    if character == -1 or character >= 128:
        return 0
    char = chr(character)
    upper, lower, digit = "A" <= char <= "Z", "a" <= char <= "z", "0" <= char <= "9"
    printable = 0x20 <= character <= 0x7e
    return (CONTROL * (character < 0x20 or character == 0x7f) |
            SPACE * (char in "\t\n\v\f\r ") |
            PUNCTUATION * (printable and not (upper or lower or digit or char == " ")) |
            PRINTABLE * printable |
            HEX_DIGIT * (digit or "A" <= char <= "F" or "a" <= char <= "f") |
            DIGIT * digit | UPPER * upper | LOWER * lower)


def packed_table():
    table = bytes(classification(character) for character in range(-1, 256))
    if len(table) != 257 or sha256(table).hexdigest() != TABLE_SHA256:
        raise ValueError("Character-class rules differ from the independent table pin")
    return table
