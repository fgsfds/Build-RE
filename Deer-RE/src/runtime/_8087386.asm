; Detect the coprocessor before floating-point initialization.
required __chk8087_, __no87
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA

segment _DATA
global __8087, __real87
__8087: db 0
__real87: db 0

segment XI
    db 0, 2
    dd __chk8087_
