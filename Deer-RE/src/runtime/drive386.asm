; DOS numbers drives from zero. The runtime numbers drives from one.
bits 32

segment _TEXT public use32 class=CODE align=2
global _dos_getdrive_, _dos_setdrive_

%include "drive386.inc"

segment _DATA public use32 class=DATA align=2
