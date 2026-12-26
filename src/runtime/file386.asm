; DOS file services. Preserve carry until the status translator sees it.
bits 32

; Declare before _TEXT so NASM uses the callee as the OMF frame.
extern __doserror_

segment _TEXT public use32 class=CODE align=2
global _dos_close_, _dos_commit_, _dos_open_

_dos_close_:
    push ebx
    mov bx, ax
    mov ah, 0x3e
    int 0x21
    call __doserror_
    pop ebx
    ret

_dos_commit_:
    push ebx
    mov bx, ax
    mov ah, 0x68
    clc
    int 0x21
    call __doserror_
    pop ebx
    ret

; Path in EAX, mode in DL, address of the returned handle in EBX.
_dos_open_:
    xchg eax, edx
    mov ah, 0x3d
    int 0x21
    jc .status
    mov [ebx], eax
.status:
    call __doserror_
    ret

segment _DATA public use32 class=DATA align=2
