; Return zero on success. On error, publish errno and return the original DOS status.
bits 32

; Declare before _TEXT so NASM uses the callee as the OMF frame.
extern __set_errno_dos_

segment _TEXT public use32 class=CODE align=2
global __doserror_

%include "error386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
