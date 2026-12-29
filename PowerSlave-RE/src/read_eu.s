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
    sub esp, 0x10
    push eax
    mov ebp, edx
    call __IOMode_
    mov dword ptr [esp + 8], eax
    test eax, eax
    jne read_at_002b
    {noimm8s} mov eax, 4
read_at_001c:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp read_at_00f3
read_at_002b:
    test al, 1
    jne read_at_0036
    {noimm8s} mov eax, 6
    jmp read_at_001c
read_at_0036:
    test al, 0x40
    je read_at_0062
    mov ecx, ebx
    mov ebx, dword ptr [esp]
    mov ah, 0x3f
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edi, eax
    mov esi, eax
    test eax, eax
    {disp32} jge read_at_00f1
    xor eax, eax
    mov ax, di
read_at_0058:
    call __set_errno_dos_
    {disp32} jmp read_at_00f3
read_at_0062:
    mov dword ptr [esp + 0xc], ebx
    xor esi, esi
read_at_0068:
    mov ecx, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp]
    mov edx, ebp
    mov ah, 0x3f
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov ebx, eax
    mov edi, eax
    mov dword ptr [esp + 4], eax
    test eax, eax
    jge read_at_008c
    xor eax, eax
    mov ax, bx
    jmp read_at_0058
read_at_008c:
    je read_at_00f1
    xor edi, eax
    mov eax, ebp
    lea ecx, [ebx + ebp]
    xor edx, edx
    mov dword ptr [esp + 0x10], ecx
    jmp read_at_00ce
read_at_009d:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x1a
    jne read_at_00be
    mov ebp, dword ptr [esp + 4]
    mov edx, edi
    {noimm8s} mov ebx, 1
    sub edx, ebp
    mov eax, dword ptr [esp]
    inc edx
    call _lseek_
    jmp read_at_00f1
read_at_00be:
    cmp ebx, 0xd
    je read_at_00cc
    mov ebx, edx
    inc esi
    mov cl, byte ptr [eax]
    inc edx
    mov byte ptr [ebx + ebp], cl
read_at_00cc:
    inc eax
    inc edi
read_at_00ce:
    cmp eax, dword ptr [esp + 0x10]
    jb read_at_009d
    mov ecx, dword ptr [esp + 0xc]
    mov ah, byte ptr [esp + 9]
    sub ecx, edx
    add ebp, edx
    mov dword ptr [esp + 0xc], ecx
    test ah, 0x20
    jne read_at_00f1
    test ecx, ecx
    {disp32} jne read_at_0068
read_at_00f1:
    mov eax, esi
read_at_00f3:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
