# Reconstructed write module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
write_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0x18
    push eax
    push edx
    push ebx
    call __IOMode_
    mov edx, eax
    mov dword ptr [ebp - 0x18], eax
    test eax, eax
    jne write_at_002e
    {noimm8s} mov eax, 4
write_at_001f:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp write_at_01ca
write_at_002e:
    test al, 2
    jne write_at_0039
    {noimm8s} mov eax, 6
    jmp write_at_001f
write_at_0039:
    test al, 0x80
    je write_at_0070
    mov ebx, dword ptr [ebp - 0x1c]
    xor edx, eax
    mov al, 2
    mov ah, 0x42
    mov ecx, edx
    shr ecx, 0x10
    int 0x21
    rcl dx, 1
    ror dx, 1
    shl edx, 0x10
    mov dx, ax
    mov dword ptr [ebp - 0x10], edx
    test edx, edx
    jge write_at_0070
write_at_0060:
    xor eax, eax
    mov ax, word ptr [ebp - 0x10]
    call __set_errno_dos_
    {disp32} jmp write_at_01ca
write_at_0070:
    test byte ptr [ebp - 0x18], 0x40
    je write_at_00ab
    mov ebx, dword ptr [ebp - 0x1c]
    mov edx, dword ptr [ebp - 0x20]
    mov ecx, dword ptr [ebp - 0x24]
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    mov dword ptr [ebp - 0x10], eax
    test eax, eax
    jl write_at_0060
    cmp eax, dword ptr [ebp - 0x24]
    {disp32} je write_at_01c7
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov dword ptr [ebp - 0x24], edx
    {disp32} jmp write_at_01c7
write_at_00ab:
    call stackavail_
    mov edx, eax
    {noimm8s} cmp eax, 0xb0
    jae write_at_00be
    call __STKOVERFLOW_
write_at_00be:
    {noimm8s} mov edi, 0x200
    {noimm8s} cmp edx, 0x230
    jae write_at_00d0
    {noimm8s} mov edi, 0x80
write_at_00d0:
    lea eax, [edi + 3]
    xor edx, edx
    and al, 0xfc
    xor esi, esi
    sub esp, eax
    mov dword ptr [ebp - 4], edx
    mov dword ptr [ebp - 0x14], edx
    mov eax, dword ptr [ebp - 0x20]
    mov dword ptr [ebp - 8], esp
    mov dword ptr [ebp - 0xc], eax
write_at_00ea:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [ebp - 0x24]
    {disp32} jae write_at_0191
    mov eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax], 0xa
    jne write_at_0146
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [esi + eax], 0xd
    inc esi
    cmp esi, edi
    jne write_at_0146
    mov ebx, dword ptr [ebp - 0x1c]
    mov edx, eax
    mov ecx, edi
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [ebp - 0x10], eax
    test eax, eax
    {disp32} jl write_at_0060
    cmp eax, edi
    je write_at_013e
write_at_012a:
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov eax, dword ptr [ebp - 0x14]
    add eax, esi
    {disp32} jmp write_at_01ca
write_at_013e:
    mov eax, dword ptr [ebp - 4]
    xor esi, edi
    mov dword ptr [ebp - 0x14], eax
write_at_0146:
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp - 0xc]
    mov ebx, dword ptr [ebp - 0xc]
    mov ecx, dword ptr [ebp - 4]
    inc ebx
    inc ecx
    mov dl, byte ptr [edx]
    mov dword ptr [ebp - 0xc], ebx
    mov byte ptr [esi + eax], dl
    inc esi
    mov dword ptr [ebp - 4], ecx
    cmp esi, edi
    jne write_at_00ea
    mov ebx, dword ptr [ebp - 0x1c]
    mov edx, eax
    mov ecx, edi
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [ebp - 0x10], eax
    test eax, eax
    {disp32} jl write_at_0060
    cmp eax, edi
    jne write_at_012a
    mov eax, dword ptr [ebp - 4]
    xor esi, edi
    mov dword ptr [ebp - 0x14], eax
    {disp32} jmp write_at_00ea
write_at_0191:
    test esi, esi
    je write_at_01c7
    mov ebx, dword ptr [ebp - 0x1c]
    mov edx, dword ptr [ebp - 8]
    mov ecx, esi
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    mov dword ptr [ebp - 0x10], eax
    test eax, eax
    {disp32} jl write_at_0060
    cmp eax, esi
    je write_at_01c7
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov eax, dword ptr [ebp - 0x14]
    add eax, edx
    jmp write_at_01ca
write_at_01c7:
    mov eax, dword ptr [ebp - 0x24]
write_at_01ca:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
