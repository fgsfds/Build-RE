; Adapted from Fate-RE 7ed10a02, src/runtime/dosio.inc.
; EAX = handle, CX:EBX = buffer, EDX = count. The stack holds the result pointer.
bits 32

; Declare before _TEXT so NASM uses the callee as the OMF frame.
extern __doserror_

segment _TEXT public use32 class=CODE align=2
global _dos_read_, _dos_write_

%include "io386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
