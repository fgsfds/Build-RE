; Watcom byte and dword pattern fills adapted from Fate-RE. See README.md.
bits 32

segment _TEXT public use32 class=CODE align=16
global __STOSB, __STOSD

%include "__stos.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
