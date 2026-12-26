; Repeat the low byte of EDX and fill EBX bytes at EAX.
bits 32

segment _TEXT public use32 class=CODE align=16
extern __STOSB
global memset_

memset_:
    push eax
    push ecx
    mov dh, dl
    shl edx, 8
    mov dl, dh
    shl edx, 8
    mov dl, dh
    mov ecx, ebx
    call __STOSB
    pop ecx
    pop eax
    ret

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
