; The initial entry in _RWD_matherr dispatches to the user-overridable
; matherr callback. Leave the argument in EAX for the tail call.
bits 32
extern matherr_
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __matherr
segment _TEXT

__matherr:
    jmp matherr_
