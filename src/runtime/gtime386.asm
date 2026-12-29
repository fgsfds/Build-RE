; Watcom 10.5 DOS date and time. Adapted from PowerSlave-RE 17bb5665.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global _dos_getdate_, _dos_gettime_

segment _TEXT
%include "gtime386.inc"
