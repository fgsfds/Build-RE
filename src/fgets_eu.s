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
    mov esi, eax
    mov ecx, edx
    mov edx, esi
    mov ah, byte ptr [ebx + 0xc]
    mov edi, dword ptr [ebx + 0xc]
    and ah, 0xcf
    and edi, 0x30
    mov byte ptr [ebx + 0xc], ah
fgets_at_001c:
    dec ecx
    test ecx, ecx
    jle fgets_at_0040
    mov eax, ebx
    call fgetc_
    mov dword ptr [esp], eax
    cmp eax, -1
    je fgets_at_0040
    mov al, byte ptr [esp]
    mov byte ptr [edx], al
    {noimm8s} and eax, 0xff
    inc edx
    cmp eax, 0xa
    jne fgets_at_001c
fgets_at_0040:
    cmp dword ptr [esp], -1
    jne fgets_at_0054
    cmp edx, esi
    je fgets_at_0050
    test byte ptr [ebx + 0xc], 0x20
    je fgets_at_0054
fgets_at_0050:
    xor esi, esi
    jmp fgets_at_0057
fgets_at_0054:
    mov byte ptr [edx], 0
fgets_at_0057:
    mov ebp, dword ptr [ebx + 0xc]
    or ebp, edi
    mov eax, esi
    mov dword ptr [ebx + 0xc], ebp
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
