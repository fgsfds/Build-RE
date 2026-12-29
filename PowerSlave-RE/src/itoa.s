# Reconstructed itoa module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_Alphabet:
    # Radix digits 0..35, followed by the C string terminator.
    .asciz "0123456789abcdefghijklmnopqrstuvwxyz"
utoa_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov ebp, edx
    mov edi, ebx
    mov esi, edx
    xor dl, dl
    lea ecx, [esp + 1]
    mov byte ptr [esp], dl
itoa_at_003b:
    lea ebx, [esp + 0x24]
    mov dword ptr [esp + 0x24], edi
    xor edx, edx
    div dword ptr [ebx]
    mov dword ptr [ebx], eax
    mov al, byte ptr cs:[edx + _Alphabet]
    mov byte ptr [ecx], al
    mov eax, dword ptr [esp + 0x24]
    inc ecx
    test eax, eax
    jne itoa_at_003b
itoa_at_005b:
    dec ecx
    mov al, byte ptr [ecx]
    mov byte ptr [esi], al
    inc esi
    test al, al
    jne itoa_at_005b
    mov eax, ebp
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
_itoa_:
    push ecx
    mov ecx, edx
    cmp ebx, 0xa
    jne itoa_at_0081
    test eax, eax
    jge itoa_at_0081
    neg eax
    mov byte ptr [edx], 0x2d
    inc edx
itoa_at_0081:
    call utoa_
    mov eax, ecx
    pop ecx
    ret
ps_module_end:
