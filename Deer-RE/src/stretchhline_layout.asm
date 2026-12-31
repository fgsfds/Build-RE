; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the stretchhline_ pixel groups in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

; The raw loop saves the destination and the low step. The original
; patches that step directly into four separate SUB instructions.
low_step       equ 0
destination    equ 4
carry          equ 8
frame_size     equ 12
first_low_1    equ 088888888h
second_low_1   equ 088888888h
first_low_2    equ 088888888h
second_low_2   equ 088888888h

; PUSH EBP is common. The original shifts EBX before the signed
; extraction and counter mask. Watcom shifts it after both.
compiled_entry:
    sub esp, frame_size
    mov [esp+destination], edi
    mov eax, ebx
original_entry:
    mov eax, ebx
    shl ebx, 16

compiled_phase:
    shl ebx, 16
original_phase:
    or ecx, ebx

; ADD ESI,EAX advances the first pointer. EAX then receives the step.
compiled_pack:
    or ecx, ebx
original_pack:

; Watcom adds the fractional step before extracting its signed high
; half. The original adds it immediately before ADC consumes carry.
compiled_add:
    add ecx, eax
original_add:

%macro expand_carry 0
    setb byte [esp+carry]
    movzx edi, byte [esp+carry]
    add edi, ebp
%endmacro

compiled_second:
    cmp ecx, eax
    expand_carry
    add esi, edi
    mov edi, eax
original_second:
    add ecx, eax
    adc esi, ebp

; The doubled low step stays in EAX for all four shared patch writes.
compiled_double:
    cmp eax, edi
    expand_carry
    add ebp, edi
original_double:
    adc ebp, ebp

; INC CH precedes a zero-displacement jump in the original.
; Its target is the first shared pixel load.
compiled_loop:
    mov [esp+low_step], eax
original_loop:
    jmp short $ + 2

; Before the second pixel in each pair, a spare byte of EAX holds
; the borrow. The original consumes the same bit with SBB.
%macro first_fraction 1
    cmp ebx, [esp+low_step]
    setb %1
    movzx edi, %1
    sub ebx, [esp+low_step]
%endmacro
%macro first_integer 0
    add edi, ebp
    sub edx, edi
%endmacro
%macro second_pixel 1
    cmp ecx, [esp+low_step]
    setb byte [esp+carry]
    movzx edi, byte [esp+carry]
    sub ecx, [esp+low_step]
    add edi, ebp
    sub esi, edi
    mov edi, [esp+destination]
    sub ecx, %1
    sbb esi, ebp
%endmacro

compiled_first:
    first_fraction ah
    first_integer
original_first:
    sub ebx, first_low_1
    sbb edx, ebp

first_pair_end:
    second_pixel second_low_1

; The compiler supplies SUB EDI,4 and SHL EAX,16. The next low-byte
; load falls between the fractional and integer parts of the step.
compiled_later:
    mov [esp+destination], edi
    first_fraction al
original_later:
    sub ebx, first_low_2

compiled_borrow:
    first_integer
original_borrow:
    sbb edx, ebp

second_pair_end:
    second_pixel second_low_2

; Both DEC instructions stay in the compiler output, as do the
; dword store, POP EBP and RET. Both back edges lead to MOV AL,[EDX].
compiled_low_repeat:
    jnz short $ - (203 - 101)
original_low_repeat:
    jnz short $ - (113 - 63)
compiled_high_repeat:
    jnz short $ - (207 - 101)
original_high_repeat:
    jnz short $ - (117 - 63)

compiled_exit:
    add esp, frame_size
original_exit:
