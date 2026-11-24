# Reconstructed fgets module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fgets_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    mov ecx, edx
    mov edx, edi
    mov ah, byte ptr [ebx + 0xc]
    mov ebp, dword ptr [ebx + 0xc]
    and ah, 0xcf
    and ebp, 0x30
    mov byte ptr [ebx + 0xc], ah
fgets_at_001c:
    dec ecx
    test ecx, ecx
    jle fgets_at_003a
    mov eax, ebx
    call fgetc_
    mov dword ptr [esp], eax
    cmp eax, -1
    je fgets_at_003a
    mov al, byte ptr [esp]
    mov byte ptr [edx], al
    inc edx
    cmp al, 0xa
    jne fgets_at_001c
fgets_at_003a:
    cmp dword ptr [esp], -1
    jne fgets_at_004e
    cmp edx, edi
    je fgets_at_004a
    test byte ptr [ebx + 0xc], 0x20
    je fgets_at_004e
fgets_at_004a:
    xor edi, edi
    jmp fgets_at_0051
fgets_at_004e:
    mov byte ptr [edx], 0
fgets_at_0051:
    mov esi, dword ptr [ebx + 0xc]
    or esi, ebp
    mov eax, edi
    mov dword ptr [ebx + 0xc], esi
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
