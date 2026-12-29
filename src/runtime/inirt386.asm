; The boundaries have distinct segments even when the tables are empty.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA
global __InitRtns, __FiniRtns
segment XIB
start_XIB:
segment XIE
start_XIE:
segment YIB
start_YIB:
segment YIE
start_YIE:

segment _TEXT
%define ptr
%macro LOAD_BOUND 2
    ds mov %1, %2 wrt DGROUP
%endmacro
%include "inirt.inc"
