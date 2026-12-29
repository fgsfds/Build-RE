; Watcom strcmp checks four dwords per pass. EAX and EDX point at the strings.
bits 32

segment _TEXT public use32 class=CODE align=16
global strcmp_

%include "cmp386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
