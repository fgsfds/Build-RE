; Apogee Sound System 1.1, Copyright (C) 1994-1995 Apogee Software, Ltd.
; GPL-2.0-or-later. See COPYING and SOURCE.md.
; Adapted from MV_MIX16.ASM for NASM. These routines modify their own
; operands. Keep the code writable and the setup and loops together.
%include "mixomf.inc"

extern _MV_HarshClipTable:wrt FLAT
extern _MV_MixDestination:wrt FLAT
extern _MV_MixPosition:wrt FLAT
extern _MV_LeftVolume:wrt FLAT
extern _MV_RightVolume:wrt FLAT
extern _MV_SampleSize:wrt FLAT
extern _MV_RightChannelOffset:wrt FLAT

; eax - position
; edx - rate
; ebx - start
; ecx - number of samples to mix

global MV_Mix8BitMono16_
MV_Mix8BitMono16_:
; Two at once
    pushad
    rr      mov, ebp, eax

    rr      mov, esi, ebx                       ; Source pointer
    inc     esi

; Sample size
    mov     ebx, [_MV_SampleSize]
    mov     eax, apatch7+2 wrt FLAT
    mov     [eax], bl
    mov     eax, apatch8+2 wrt FLAT
    mov     [eax], bl
    mov     eax, apatch9+3 wrt FLAT
    mov     [eax], bl

; Volume table ptr
    mov     ebx, [_MV_LeftVolume]               ; Since we're mono, use left volume
    mov     eax, apatch1+4 wrt FLAT
    mov     [eax], ebx
    mov     eax, apatch2+4 wrt FLAT
    mov     [eax], ebx

; Harsh Clip table ptr
    mov     ebx, [_MV_HarshClipTable]
    add     ebx, 128
    mov     eax, apatch3+2 wrt FLAT
    mov     [eax], ebx
    mov     eax, apatch4+2 wrt FLAT
    mov     [eax], ebx

; Rate scale ptr
    mov     eax, apatch5+2 wrt FLAT
    mov     [eax], edx
    mov     eax, apatch6+2 wrt FLAT
    mov     [eax], edx

    mov     edi, [_MV_MixDestination]           ; Get the position to write to

; Number of samples to mix
    shr     ecx, 1                              ; process complete pairs
    cmp     ecx, 0
    je      exit8m

; eax - scratch
; ebx - scratch
; edx - scratch
; ecx - count
; edi - destination
; esi - source
; ebp - frac pointer

    rr      mov, eax, ebp                       ; begin calculating first sample
    rr      add, ebp, edx                       ; advance frac pointer
    shr     eax, 16                             ; finish calculation for first sample

    rr      mov, ebx, ebp                       ; begin calculating second sample
    rr      add, ebp, edx                       ; advance frac pointer
    shr     ebx, 16                             ; finish calculation for second sample

    movsx   eax, byte [esi+2*eax]               ; get first sample
    movsx   ebx, byte [esi+2*ebx]               ; get second sample
    add     eax, 80h
    add     ebx, 80h

    align_loop
mix8Mloop:
    movzx   edx, byte [edi]                     ; get current sample from destination
apatch1:
    movsx   eax, byte [nosplit 2*eax+MIX_OPERAND]; volume translate first sample
apatch2:
    movsx   ebx, byte [nosplit 2*ebx+MIX_OPERAND]; volume translate second sample
    rr      add, eax, edx                       ; mix first sample
apatch9:
    movzx   edx, byte [edi + 1]                 ; get current sample from destination
apatch3:
    mov     eax, [eax + MIX_OPERAND]            ; harsh clip new sample
    rr      add, ebx, edx                       ; mix second sample
    mov     [edi], al                           ; write new sample to destination
    rr      mov, edx, ebp                       ; begin calculating third sample
apatch4:
    mov     ebx, [ebx + MIX_OPERAND]            ; harsh clip new sample
apatch5:
    add     ebp, MIX_OPERAND                    ; advance frac pointer
    shr     edx, 16                             ; finish calculation for third sample
    rr      mov, eax, ebp                       ; begin calculating fourth sample
apatch7:
    add     edi, 2                              ; move destination to second sample
    shr     eax, 16                             ; finish calculation for fourth sample
    mov     [edi], bl                           ; write new sample to destination
apatch6:
    add     ebp, MIX_OPERAND                    ; advance frac pointer
    movsx   ebx, byte [esi+2*eax]               ; get fourth sample
    movsx   eax, byte [esi+2*edx]               ; get third sample
    add     ebx, 80h
    add     eax, 80h
apatch8:
    add     edi, 2                              ; move destination to third sample
    dec     ecx                                 ; decrement count
    jnz     mix8Mloop                           ; loop

    mov     [_MV_MixDestination], edi           ; Store the current write position
    mov     [_MV_MixPosition], ebp              ; return position
exit8m:
    popad
    ret

; eax - position
; edx - rate
; ebx - start
; ecx - number of samples to mix

global MV_Mix8BitStereo16_
MV_Mix8BitStereo16_:
    pushad
    rr      mov, ebp, eax

    rr      mov, esi, ebx                       ; Source pointer
    inc     esi

; Sample size
    mov     ebx, [_MV_SampleSize]
    mov     eax, bpatch8+2 wrt FLAT
    mov     [eax], bl

; Right channel offset
    mov     ebx, [_MV_RightChannelOffset]
    mov     eax, bpatch6+3 wrt FLAT
    mov     [eax], ebx
    mov     eax, bpatch7+2 wrt FLAT
    mov     [eax], ebx

; Volume table ptr
    mov     ebx, [_MV_LeftVolume]
    mov     eax, bpatch1+4 wrt FLAT
    mov     [eax], ebx

    mov     ebx, [_MV_RightVolume]
    mov     eax, bpatch2+4 wrt FLAT
    mov     [eax], ebx

; Rate scale ptr
    mov     eax, bpatch3+2 wrt FLAT
    mov     [eax], edx

; Harsh Clip table ptr
    mov     ebx, [_MV_HarshClipTable]
    add     ebx, 128
    mov     eax, bpatch4+2 wrt FLAT
    mov     [eax], ebx
    mov     eax, bpatch5+2 wrt FLAT
    mov     [eax], ebx

    mov     edi, [_MV_MixDestination]           ; Get the position to write to

; Number of samples to mix
    cmp     ecx, 0
    je      short EXIT8S

; eax - scratch
; ebx - scratch
; edx - scratch
; ecx - count
; edi - destination
; esi - source
; ebp - frac pointer

    rr      mov, eax, ebp                       ; begin calculating first sample
    shr     eax, 16                             ; finish calculation for first sample

    movsx   ebx, byte [esi+2*eax]               ; get first sample
    add     ebx, 80h

    align_loop
mix8Sloop:
bpatch1:
    movsx   eax, byte [nosplit 2*ebx+MIX_OPERAND]; volume translate left sample
    movzx   edx, byte [edi]                     ; get current sample from destination
bpatch2:
    movsx   ebx, byte [nosplit 2*ebx+MIX_OPERAND]; volume translate right sample
    rr      add, eax, edx                       ; mix left sample
bpatch3:
    add     ebp, MIX_OPERAND                    ; advance frac pointer
bpatch6:
    movzx   edx, byte [edi+MIX_OPERAND]         ; get current sample from destination
bpatch4:
    mov     eax, [eax + MIX_OPERAND]            ; harsh clip left sample
    rr      add, ebx, edx                       ; mix right sample
    mov     [edi], al                           ; write left sample to destination
bpatch5:
    mov     ebx, [ebx + MIX_OPERAND]            ; harsh clip right sample
    rr      mov, edx, ebp                       ; begin calculating second sample
bpatch7:
    mov     [edi+MIX_OPERAND], bl               ; write right sample to destination
    shr     edx, 16                             ; finish calculation for second sample
bpatch8:
    add     edi, 1                              ; move destination to second sample
    movsx   ebx, byte [esi+2*edx]               ; get second sample
    add     ebx, 80h
    dec     ecx                                 ; decrement count
    jnz     mix8Sloop                           ; loop

    mov     [_MV_MixDestination], edi           ; Store the current write position
    mov     [_MV_MixPosition], ebp              ; return position

EXIT8S:
    popad
    ret

; eax - position
; edx - rate
; ebx - start
; ecx - number of samples to mix

global MV_Mix16BitMono16_
MV_Mix16BitMono16_:
    pushad
    rr      mov, ebp, eax

    rr      mov, esi, ebx                       ; Source pointer

; Sample size
    mov     ebx, [_MV_SampleSize]
    mov     eax, cpatch4+2 wrt FLAT
    mov     [eax], bl
    mov     eax, cpatch5+3 wrt FLAT
    mov     [eax], bl

; Volume table ptr
    mov     ebx, [_MV_LeftVolume]
    mov     eax, cpatch2+4 wrt FLAT
    mov     [eax], ebx
    mov     eax, cpatch1+4 wrt FLAT
    inc     ebx
    mov     [eax], ebx

; Rate scale ptr
    mov     eax, cpatch3+2 wrt FLAT
    mov     [eax], edx

    mov     edi, [_MV_MixDestination]           ; Get the position to write to

; Number of samples to mix
    cmp     ecx, 0
    je      near EXIT16M

; eax - scratch
; ebx - scratch
; edx - scratch
; ecx - count
; edi - destination
; esi - source
; ebp - frac pointer

    rr      mov, ebx, ebp                       ; begin calculating first sample
    rr      add, ebp, edx                       ; advance frac pointer
    shr     ebx, 16                             ; finish calculation for first sample
    movzx   eax, word [esi+2*ebx]               ; get low byte of sample
    xor     eax, 8000h
    movzx   ebx, ah
    rr      sub, ah, ah

    movsx   edx, word [edi]                     ; get current sample from destination

    align_loop
mix16Mloop:
cpatch1:
    movsx   eax, byte [nosplit 2*eax+MIX_OPERAND]; volume translate low byte of sample
cpatch2:
    movsx   ebx, word [nosplit 2*ebx+MIX_OPERAND]; volume translate high byte of sample
    lea     eax, [ eax + ebx + 80h ]            ; mix high byte of sample
    rr      add, eax, edx                       ; mix low byte of sample
cpatch5:
    movsx   edx, word [edi + 2]                 ; get current sample from destination

    cmp     eax, -32768                         ; Harsh clip sample
    jge     short m16skip1
    mov     eax, -32768
    jmp     short m16skip2
m16skip1:
    cmp     eax, 32767
    jle     short m16skip2
    mov     eax, 32767
m16skip2:
    rr      mov, ebx, ebp                       ; begin calculating second sample
    mov     [edi], ax                           ; write new sample to destination

    shr     ebx, 16                             ; finish calculation for second sample
cpatch3:
    add     ebp, MIX_OPERAND                    ; advance frac pointer

    movzx   eax, word [esi+2*ebx]               ; get second sample
cpatch4:
    add     edi, 2                              ; move destination to second sample
    xor     eax, 8000h
    movzx   ebx, ah
    rr      sub, ah, ah

    dec     ecx                                 ; decrement count
    jnz     mix16Mloop                          ; loop

    mov     [_MV_MixDestination], edi           ; Store the current write position
    mov     [_MV_MixPosition], ebp              ; return position
EXIT16M:
    popad
    ret

; eax - position
; edx - rate
; ebx - start
; ecx - number of samples to mix

global MV_Mix16BitStereo16_
MV_Mix16BitStereo16_:
    pushad
    rr      mov, ebp, eax

    rr      mov, esi, ebx                       ; Source pointer

; Sample size
    mov     ebx, [_MV_SampleSize]
    mov     eax, dpatch9+2 wrt FLAT
    mov     [eax], bl

; Right channel offset
    mov     ebx, [_MV_RightChannelOffset]
    mov     eax, dpatch7+3 wrt FLAT
    mov     [eax], ebx
    mov     eax, dpatch8+3 wrt FLAT
    mov     [eax], ebx

; Volume table ptr
    mov     ebx, [_MV_LeftVolume]
    mov     eax, dpatch1+4 wrt FLAT
    mov     [eax], ebx
    mov     eax, dpatch2+4 wrt FLAT
    inc     ebx
    mov     [eax], ebx

    mov     ebx, [_MV_RightVolume]
    mov     eax, dpatch3+4 wrt FLAT
    mov     [eax], ebx
    mov     eax, dpatch4+4 wrt FLAT
    inc     ebx
    mov     [eax], ebx

; Rate scale ptr
    mov     eax, dpatch5+2 wrt FLAT
    mov     [eax], edx

; Source ptr
    mov     eax, dpatch6+4 wrt FLAT
    mov     [eax], esi

    mov     edi, [_MV_MixDestination]           ; Get the position to write to

; Number of samples to mix
    cmp     ecx, 0
    je      exit16S

; eax - scratch
; ebx - scratch
; edx - scratch
; esi - scratch
; ecx - count
; edi - destination
; ebp - frac pointer

    rr      mov, ebx, ebp                       ; begin calculating first sample
    shr     ebx, 16                             ; finish calculation for first sample

    movzx   edx, word [esi+2*ebx]               ; get first sample
    xor     edx, 8000h                          ; Change from signed to unsigned
    movzx   esi, dh                             ; put high byte in esi
    rr      sub, dh, dh                         ; lo byte in edx

    align_loop
mix16Sloop:
; Left channel
dpatch1:
    movsx   eax, word [nosplit 2*esi+MIX_OPERAND]; volume translate high byte of sample
dpatch2:
    movsx   ebx, byte [nosplit 2*edx+MIX_OPERAND]; volume translate low byte of sample
    lea     eax, [ eax + ebx + 80h ]            ; mix high byte of sample

; Right channel
dpatch3:
    movsx   esi, word [nosplit 2*esi+MIX_OPERAND]; volume translate high byte of sample
dpatch4:
    movsx   ebx, byte [nosplit 2*edx+MIX_OPERAND]; volume translate low byte of sample
    lea     ebx, [ esi + ebx + 80h ]            ; mix high byte of sample

dpatch7:
; The historical left mix starts with the old right sample. The next
; load also reads that word before either channel has been overwritten.
    movsx   edx, word [edi+MIX_OPERAND]         ; get current sample from destination
dpatch5:
    add     ebp, MIX_OPERAND                    ; advance frac pointer

    rr      add, eax, edx                       ; mix left sample

    cmp     eax, -32768                         ; Harsh clip sample
    jge     short s16skip1
    mov     eax, -32768
    jmp     short s16skip2
s16skip1:
    cmp     eax, 32767
    jle     short s16skip2
    mov     eax, 32767
s16skip2:
    movsx   edx, word [edi+2]                   ; get current sample from destination
    mov     [edi], ax                           ; write left sample to destination
    rr      add, ebx, edx                       ; mix right sample

    cmp     ebx, -32768                         ; Harsh clip sample
    jge     short s16skip3
    mov     ebx, -32768
    jmp     short s16skip4
s16skip3:
    cmp     ebx, 32767
    jle     short s16skip4
    mov     ebx, 32767
s16skip4:

    rr      mov, edx, ebp                       ; begin calculating second sample
dpatch8:
    mov     [edi+MIX_OPERAND], bx               ; write right sample to destination
    shr     edx, 16                             ; finish calculation for second sample
dpatch9:
    add     edi, 4                              ; move destination to second sample

dpatch6:
    movzx   edx, word [nosplit 2*edx+MIX_OPERAND]; get second sample
    xor     edx, 8000h                          ; Change from signed to unsigned
    movzx   esi, dh                             ; put high byte in esi
    rr      sub, dh, dh                         ; lo byte in edx

    dec     ecx                                 ; decrement count
    jnz     mix16Sloop                          ; loop

    mov     [_MV_MixDestination], edi           ; Store the current write position
    mov     [_MV_MixPosition], ebp              ; return position
exit16S:
    popad
    ret
