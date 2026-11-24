; Initial three-word state used and reset by the DOS game's InitRandom routine.
bits 32
org CODE_ORG
_randA: dd 0
_randB: dd 0x11111111
_randC: dd 0x01010101
