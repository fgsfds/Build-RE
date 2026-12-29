; Argument count and vector populated at startup priority 32.
required __Init_Argv_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA

segment _DATA
global __argc, __argv
__argc: dd 0
__argv: dd 0

segment XI
    db 0, 32
    dd __Init_Argv_
