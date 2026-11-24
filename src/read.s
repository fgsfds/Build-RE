# Reconstructed read module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
read_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    mov ebp, edx
    mov ecx, ebx
    call __IOMode_
    mov edx, eax
    mov dword ptr [esp + 0xc], eax
    test eax, eax
    jne read_at_002f
    {noimm8s} mov eax, 4
read_at_0020:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp read_at_010b
read_at_002f:
    test al, 1
    jne read_at_003a
    {noimm8s} mov eax, 6
    jmp read_at_0020
read_at_003a:
    test al, 0x40
    je read_at_0068
    mov ebx, dword ptr [esp]
    mov edx, ebp
    mov ah, 0x3f
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [esp + 8], eax
    test eax, eax
    {disp32} jge read_at_0107
    xor eax, eax
    mov ax, si
read_at_005e:
    call __set_errno_dos_
    {disp32} jmp read_at_010b
read_at_0068:
    xor edx, eax
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp + 8], edx
read_at_0072:
    mov ebx, dword ptr [esp]
    mov ecx, dword ptr [esp + 4]
    mov edx, ebp
    mov ah, 0x3f
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov ebx, eax
    mov esi, eax
    mov dword ptr [esp + 0x10], eax
    test eax, eax
    jge read_at_0096
    xor eax, eax
    mov ax, bx
    jmp read_at_005e
read_at_0096:
    {disp32} je read_at_0107
    mov esi, dword ptr [esp + 8]
    mov eax, ebp
    xor edi, edi
    lea ecx, [ebx + ebp]
    xor edx, edx
    mov dword ptr [esp + 0x14], ecx
    jmp read_at_00e0
read_at_00af:
    mov bl, byte ptr [eax]
    cmp bl, 0x1a
    jne read_at_00d0
    mov ebp, dword ptr [esp + 0x10]
    mov edx, edi
    mov eax, dword ptr [esp]
    sub edx, ebp
    {noimm8s} mov ebx, 1
    inc edx
    call _lseek_
    mov eax, esi
    jmp read_at_010b
read_at_00d0:
    cmp bl, 0xd
    je read_at_00de
    mov ebx, edx
    inc esi
    mov cl, byte ptr [eax]
    inc edx
    mov byte ptr [ebx + ebp], cl
read_at_00de:
    inc eax
    inc edi
read_at_00e0:
    cmp eax, dword ptr [esp + 0x14]
    jb read_at_00af
    mov ecx, dword ptr [esp + 4]
    mov ah, byte ptr [esp + 0xd]
    mov dword ptr [esp + 8], esi
    sub ecx, edx
    add ebp, edx
    mov dword ptr [esp + 4], ecx
    test ah, 0x20
    jne read_at_0107
    test ecx, ecx
    {disp32} jne read_at_0072
read_at_0107:
    mov eax, dword ptr [esp + 8]
read_at_010b:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
