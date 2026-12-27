; Watcom binary64 to binary32 conversion, EDX:EAX in and EAX out.
; The software helper flushes small results to zero and saturates
; overflows to signed infinity.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __FDFS
segment _TEXT

%include "fdfs386.inc"
