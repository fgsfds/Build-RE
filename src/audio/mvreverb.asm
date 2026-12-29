; Apogee Sound System 1.1, Copyright (C) 1994-1995 Apogee Software, Ltd.
; GPL-2.0-or-later. See COPYING and SOURCE.md.
; Adapted from MVREVERB.ASM for NASM. These routines modify their own
; operands. Keep the code writable and the setup and loops together.
%include "mixomf.inc"

; eax - source position
; edx - destination position
; ebx - Volume table
; ecx - number of samples

global MV_16BitReverb_
MV_16BitReverb_:
    rr      mov, esi, eax
    lea     edi, [edx - 2]

    align_loop
rev16loop:
    movzx   eax, word [esi]                     ; get sample
    add     edi, 2

    movzx   edx, ah
    rr      sub, ah, ah

    movsx   eax, byte [2*eax+ebx+1]             ; volume translate low byte of sample
    xor     edx, 80h

    movsx   edx, word [2*edx+ebx]               ; volume translate high byte of sample
    add     esi, 2

    lea     eax, [ eax + edx + 80h ]            ; mix high byte of sample
    dec     ecx                                 ; decrement count

    mov     [edi], ax                           ; write new sample to destination
    jnz     rev16loop                           ; loop

    ret

; eax - source position
; edx - destination position
; ebx - Volume table
; ecx - number of samples

global MV_8BitReverb_
MV_8BitReverb_:
    rr      mov, esi, eax
    lea     edi, [edx - 1]

    rr      xor, eax, eax

    align_loop
rev8loop:
    mov     al, byte [esi]                      ; get sample
    inc     edi

    mov     al, byte [2*eax+ebx]                ; volume translate sample
    inc     esi

    add     al, 80h
    dec     ecx                                 ; decrement count

    mov     [edi], al                           ; write new sample to destination
    jnz     rev8loop                            ; loop

    ret

; eax - source position
; edx - destination position
; ebx - number of samples
; ecx - shift

global MV_16BitReverbFast_
MV_16BitReverbFast_:
    rr      mov, esi, eax
    mov     eax, rpatch16+3 wrt FLAT

    mov     [eax], cl
    lea     edi, [edx - 2]

    align_loop
frev16loop:
    mov     ax, word [esi]                      ; get sample
    add     edi, 2

rpatch16:
    sar     ax, 5                               ; shift count set at entry
    add     esi, 2

    mov     [edi], ax                           ; write new sample to destination
    dec     ebx                                 ; decrement count

    jnz     frev16loop                          ; loop

    ret

; eax - source position
; edx - destination position
; ebx - number of samples
; ecx - shift

global MV_8BitReverbFast_
MV_8BitReverbFast_:
    rr      mov, esi, eax
    mov     eax, rpatch8+2 wrt FLAT

    rr      mov, edi, edx
    mov     edx, 80h

    mov     [eax], cl
    mov     eax, 80h

    shr     eax, cl

    dec     edi
    rr      sub, edx, eax

    align_loop
frev8loop:
    mov     al, byte [esi]                      ; get sample
    inc     esi

rpatch8:
    shr     eax, 5
    inc     edi

    rr      add, eax, edx

    dec     ebx                                 ; decrement count

    mov     [edi], al                           ; write new sample to destination
    jnz     frev8loop                           ; loop

    ret
