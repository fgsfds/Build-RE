# Reconstructed gtctm module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__getctime_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 0xc
    mov ebx, eax
    mov ah, 0x2a
    int 0x21
    {noimm8s} sub cx, 0x76c
    mov ch, al
    shl ecx, 0x10
    mov cx, dx
    mov dword ptr [esp + 8], ecx
    xor eax, eax
    mov al, byte ptr [esp + 0xa]
    mov dword ptr [ebx + 0x14], eax
    xor eax, eax
    mov al, byte ptr [esp + 9]
    dec eax
    mov dword ptr [ebx + 0x10], eax
    xor eax, eax
    mov al, byte ptr [esp + 8]
    mov dword ptr [ebx + 0xc], eax
    mov ah, 0x2c
    int 0x21
    shl ecx, 0x10
    mov cx, dx
    mov dword ptr [esp], ecx
    xor eax, eax
    mov al, byte ptr [esp + 3]
    xor ecx, ecx
    mov dword ptr [ebx + 8], eax
    xor eax, eax
    mov cl, byte ptr [esp]
    mov al, byte ptr [esp + 2]
    mov esi, ecx
    mov dword ptr [ebx + 4], eax
    xor eax, eax
    shl esi, 2
    mov al, byte ptr [esp + 1]
    add esi, ecx
    mov dword ptr [ebx], eax
    mov ah, 0x2a
    int 0x21
    {noimm8s} sub cx, 0x76c
    mov ch, al
    shl ecx, 0x10
    mov cx, dx
    mov dword ptr [esp + 4], ecx
    mov al, byte ptr [esp + 4]
    mov ah, byte ptr [esp + 8]
    add esi, esi
    cmp al, ah
    je gtctm_at_00b2
    cmp dword ptr [ebx + 8], 0x17
    je gtctm_at_00b2
    xor eax, eax
    mov al, byte ptr [esp + 6]
    mov dword ptr [ebx + 0x14], eax
    xor eax, eax
    mov al, byte ptr [esp + 5]
    dec eax
    mov dword ptr [ebx + 0x10], eax
    xor eax, eax
    mov al, byte ptr [esp + 4]
    mov dword ptr [ebx + 0xc], eax
gtctm_at_00b2:
    mov eax, esi
    {noimm8s} mov dword ptr [ebx + 0x20], 0xffffffff
    add esp, 0xc
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
