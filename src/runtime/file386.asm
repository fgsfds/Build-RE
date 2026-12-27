; DOS file services. Preserve carry until the status translator sees it.
bits 32

; Declare before _TEXT so NASM uses the callee as the OMF frame.
extern __doserror_

segment _TEXT public use32 class=CODE align=2
global _dos_close_, _dos_commit_, _dos_open_

%include "file386.inc"

segment _DATA public use32 class=DATA align=2
