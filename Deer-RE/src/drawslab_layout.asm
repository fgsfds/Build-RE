; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the drawslab_ column groups in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

; Setup writes eight distinct pairs of operands. Stride 1 and stride 2
; are LEA displacements so that the earlier DEC ECX supplies the flags.
palette1 equ 088888888h
palette2 equ 088888888h
palette3 equ 088888888h
palette4 equ 088888888h
palette5 equ 088888888h
palette6 equ 088888888h
palette7 equ 088888888h
palette8 equ 088888888h
stride1  equ 088888888h
stride2  equ 088888888h
stride3  equ 088888888h
stride4  equ 088888888h
stride5  equ 088888888h
stride6  equ 088888888h
stride7  equ 088888888h
stride8  equ 088888888h

; The compiler spills the initial row state. The placed wide path
; saves the same state with pushes around each complete column group.
slab_end   equ 0
slab_phase equ 4
slab_rows  equ 8
slab_dest  equ 12
slab_step  equ 16
slab_frame equ 20

%macro compiled_row 0
    mov edx, [esp+slab_phase]
    mov eax, [esp+slab_step]
    shr edx, 16
    add [esp+slab_phase], eax
%endmacro

%macro original_row 0
    mov ebp, ebx
    add ebx, edx
    shr ebp, 16
%endmacro

%macro compiled_texel 1
    mov al, [edx+ebp]
    lea edx, [eax+%1]
    mov al, [edx]
%endmacro

%macro original_texel 1
    mov al, [esi+ebp]
    mov al, [eax+%1]
%endmacro

; When several groups are needed, ESI and EBP exchange meanings.
; The following MOV AL,[ESI+EBP] is identical on both paths.
%macro group_phase 0
    mov esi, ecx
    xor eax, eax
    shr esi, 16
    add ecx, [esp+slab_step]
    original_row
    xor eax, eax
%endmacro

%macro compiled_group 0
    mov ecx, [esp+slab_phase]
    mov ebx, [esp+slab_rows]
    mov edx, [esp+slab_dest]
%endmacro

%macro original_group 0
    push ebx
    push ecx
    push edi
%endmacro

%macro restore_group 0
    pop edi
    pop ecx
    pop ebx
%endmacro

; Watcom advances EDX one stride before storing through its old value.
%macro compiled_palette 2
    sub eax, (-%1 & 0ffffffffh)
    mov al, [eax]
    sub edx, (-%2 & 0ffffffffh)
%endmacro

; Both two-byte groups test the end minus one. The earlier one has
; an extra alignment test and the later one follows the dword loop.
%macro word_limit 0
    cmp eax, [esp+slab_dest]
    jle short $ + 58
    compiled_group
    cmp edi, eax
    jge short $ + 43
    original_group
%endmacro

%macro word_store 1
    mov [edx+(-%1 & 0ffffffffh)], ax
    dec ebx
    jnz short $ - 37
    add dword [esp+slab_dest], 2
    mov [edi], ax
    add edi, %1
    dec ecx
    jnz short $ - 30
    restore_group
    add edi, 2
%endmacro

compiled_entry:
    push edx
    push esi
    push ebp
    sub esp, slab_frame
    mov [esp+slab_phase], ebx
    mov [esp+slab_rows], ecx
    mov [esp+slab_step], edx
    mov ebp, esi
    mov [esp+slab_dest], edi
original_entry:
    push ebp

; CMP EAX,2 is shared. The two short branches in the original select
; both special cases before width zero or one enters the byte loop.
compiled_width:
    jae short $ + (87 - 27)
original_width:
    je short $ + (39 - 4)
    ja short $ + (73 - 6)
    xor eax, eax

compiled_byte:
    mov edx, [esp+slab_phase]
    mov eax, [esp+slab_step]
    dec dword [esp+slab_rows]
    shr edx, 16
    add [esp+slab_phase], eax
    xor eax, eax
    compiled_texel palette1
    mov edx, [esp+slab_dest]
    mov [edx], al
    sub dword [esp+slab_dest], (-stride1 & 0ffffffffh)
    cmp dword [esp+slab_rows], 0
    jnz short compiled_byte
    jmp near $ + (565 - 82)
original_byte:
    mov ebp, ebx
    shr ebp, 16
    add ebx, edx
    dec ecx
    original_texel palette1
    mov [edi], al
    lea edi, [edi+stride1]
    jnz short original_byte
    pop ebp
    ret

; The original dispatch already tested for equality.
compiled_two:
    jne short $ + (152 - 87)
original_two:

compiled_word_row:
    mov edx, [esp+slab_phase]
    mov eax, [esp+slab_step]
    dec dword [esp+slab_rows]
    shr edx, 16
    add [esp+slab_phase], eax
original_word_row:
    mov ebp, ebx
    shr ebp, 16
    add ebx, edx

; XOR EAX,EAX precedes the texel. MOV AH,AL follows it.
compiled_word_color:
    compiled_texel palette2
    mov edx, [esp+slab_dest]
original_word_color:
    dec ecx
    original_texel palette2

compiled_word_store:
    mov [edx], ax
    sub dword [esp+slab_dest], (-stride2 & 0ffffffffh)
    cmp dword [esp+slab_rows], 0
    jnz short $ - (143 - 89)
    add esp, slab_frame
original_word_store:
    mov [edi], ax
    lea edi, [edi+stride2]
    jnz short $ - (69 - 39)

; Both special-case exits keep the compiler's POP EBP and RET.
compiled_word_exit:
    pop esi
    pop edx
original_word_exit:

; CMP EAX,4 is shared. The original clears EAX again at the loop head.
compiled_four:
    jne short $ + (224 - 155)
original_four:
    jne short $ + (123 - 76)
    xor eax, eax

compiled_dword_row:
    compiled_row
original_dword_row:
    original_row

compiled_dword_color:
    compiled_texel palette3
original_dword_color:
    original_texel palette3

; Both shift-and-copy sequences come directly from Watcom.
compiled_dword_dest:
    mov edx, [esp+slab_dest]
original_dword_dest:

compiled_dword_store:
    mov [edx], eax
    sub dword [esp+slab_dest], (-stride3 & 0ffffffffh)
    dec dword [esp+slab_rows]
    jnz short $ - (215 - 157)
    add esp, slab_frame
original_dword_store:
    mov [edi], eax
    add edi, stride3
    dec ecx
    jnz short $ - (119 - 80)

compiled_dword_exit:
    pop esi
    pop edx
original_dword_exit:

; General case. Draw the first byte only at an odd address.
compiled_odd:
    lea edx, [edi+eax]
    mov [esp+slab_end], edx
    test byte [esp+slab_dest], 1
    je short $ + (289 - 235)
    cmp edi, edx
    je short $ + (289 - 239)
    mov ecx, ebx
    mov edx, edi
    mov ebx, [esp+slab_rows]
original_odd:
    add eax, edi
    test edi, 1
    je short $ + (175 - 131)
    cmp edi, eax
    je short $ + (175 - 135)
    push eax
    original_group

odd_row:
    group_phase

compiled_odd_pixel:
    compiled_palette palette4, stride4
    mov [edx+(-stride4 & 0ffffffffh)], al
    dec ebx
    jnz short $ - (283 - 249)
    inc dword [esp+slab_dest]
original_odd_pixel:
    mov al, [eax+palette4]
    mov [edi], al
    add edi, stride4
    dec ecx
    jnz short $ - (168 - 141)
    restore_group
    pop eax
    inc edi

; Align to a dword boundary if the preceding byte was insufficient.
compiled_alignment:
    test byte [esp+slab_dest], 2
    je short $ + (362 - 294)
    mov eax, [esp+slab_end]
original_alignment:
    push eax
    test edi, 2
    je short $ + (230 - 182)

; The shared DEC EAX supplies end minus one.
align_limit:
    word_limit
align_row:
    group_phase
compiled_align_color:
    compiled_palette palette5, stride5
original_align_color:
    mov al, [eax+palette5]
align_store:
    word_store stride5

; The compiler reuses the loop condition at both edges. The original
; has separate entry and repeat tests, both included in the guards.
compiled_full_limit:
    mov eax, [esp+slab_end]
    sub eax, 3
    cmp eax, [esp+slab_dest]
    jle short $ + (442 - 372)
original_full_limit:
    mov eax, [esp]
    sub eax, 3
    cmp edi, eax
    jge short $ + (300 - 238)

compiled_full:
    compiled_group
original_full:
    original_group
full_row:
    group_phase
compiled_full_color:
    lea esi, [eax+palette6]
    mov al, [esi]
original_full_color:
    mov al, [eax+palette6]

; Watcom advances the destination between the last SHL and MOV.
compiled_full_dest:
    sub edx, (-stride6 & 0ffffffffh)
original_full_dest:

compiled_full_store:
    mov [edx+(-stride6 & 0ffffffffh)], eax
    dec ebx
    jnz short $ - (433 - 386)
    add dword [esp+slab_dest], 4
    jmp short $ - (440 - 362)
original_full_store:
    mov [edi], eax
    add edi, stride6
    dec ecx
    jnz short $ - (282 - 243)
    restore_group
    add edi, 4
    mov eax, [esp]
    sub eax, 3
    cmp edi, eax
    jl short $ - (298 - 240)

; A final word is possible when at least two columns remain.
tail_limit:
    word_limit
tail_row:
    group_phase
compiled_tail_color:
    compiled_palette palette7, stride7
original_tail_color:
    mov al, [eax+palette7]
tail_store:
    word_store stride7

; At an exact group boundary EAX holds the end address. A final byte
; instead returns its last palette result.
compiled_last:
    mov eax, [esp+slab_dest]
    cmp eax, [esp+slab_end]
    je short $ + (565 - 515)
original_last:
    pop eax
    cmp edi, eax
    je short $ + (383 - 352)

compiled_last_row:
    compiled_row
original_last_row:
    original_row

compiled_last_color:
    compiled_texel palette8
    mov edx, [esp+slab_dest]
    mov [edx], al
    sub dword [esp+slab_dest], (-stride8 & 0ffffffffh)
    dec dword [esp+slab_rows]
    jnz short $ - (563 - 517)
original_last_color:
    original_texel palette8
    mov [edi], al
    add edi, stride8
    dec ecx
    jnz short $ - (381 - 354)

compiled_exit:
    add esp, slab_frame
    pop ebp
    pop esi
    pop edx
    ret
original_exit:
    pop ebp
    ret
