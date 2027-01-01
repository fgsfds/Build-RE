; Update checkweapons. Part 1 joins the counter object and part 2
; keeps the final three bytes of alignment separate.
%ifndef WEAPON_PART
%define WEAPON_PART 0
%endif
%if WEAPON_PART = 0
bits 32
org 0x48758
%endif
%if WEAPON_PART != 2

    db 0x8d, 0x80, 0x00, 0x00, 0x00, 0x00    ; alignment, lea eax, [eax]
    db 0x8b, 0xd2    ; alignment, mov edx, edx
    push ebx
    push edx
    mov ebx, eax
    mov dx, word [eax + 0x312]
    cmp dx, 1
    jl short loc_487be
    cmp dx, 0x11
    jge short loc_487be
    test dx, dx
    je short loc_487be
    call 0x6dc5f
    test al, 1
    je short loc_48799
    movsx edx, dx
    movsx eax, word [ebx + 0x340]
    movsx edx, word [nosplit edx*2 + 0x92f0]
    jmp short loc_487b9
loc_48799:
    dec edx
    cmp dx, 6
    ja short loc_487be
    xor eax, eax
    mov ax, dx
    jmp dword cs:[eax*4 + 0x3873c]
    mov edx, 0x27d
    movsx eax, word [ebx + 0x340]
loc_487b9:
    call 0x19680
loc_487be:
    pop edx
    pop ebx
    ret
%endif
%if WEAPON_PART != 1
    db 0x8d, 0x40, 0x00    ; alignment, lea eax, [eax]
%endif
