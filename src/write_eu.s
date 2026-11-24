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
    mov dword ptr [ebp - 0x14], eax
    test eax, eax
    jne write_at_002c
    {noimm8s} mov eax, 4
write_at_001d:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp write_at_01ce
write_at_002c:
    test al, 2
    jne write_at_0037
    {noimm8s} mov eax, 6
    jmp write_at_001d
write_at_0037:
    test al, 0x80
    je write_at_006e
    mov al, 2
    mov ebx, dword ptr [ebp - 0x1c]
    xor edx, edx
    mov ah, 0x42
    mov ecx, edx
    shr ecx, 0x10
    int 0x21
    rcl dx, 1
    ror dx, 1
    shl edx, 0x10
    mov dx, ax
    mov dword ptr [ebp - 0xc], edx
    test edx, edx
    jge write_at_006e
write_at_005e:
    xor eax, eax
    mov ax, word ptr [ebp - 0xc]
    call __set_errno_dos_
    {disp32} jmp write_at_01ce
write_at_006e:
    test byte ptr [ebp - 0x14], 0x40
    je write_at_00a9
    mov ecx, dword ptr [ebp - 0x24]
    mov edx, dword ptr [ebp - 0x20]
    mov ebx, dword ptr [ebp - 0x1c]
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [ebp - 0xc], eax
    test eax, eax
    jl write_at_005e
    cmp eax, dword ptr [ebp - 0x24]
    {disp32} je write_at_01cb
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov dword ptr [ebp - 0x24], esi
    {disp32} jmp write_at_01cb
write_at_00a9:
    call stackavail_
    mov edx, eax
    {noimm8s} cmp eax, 0xb0
    jae write_at_00bc
    call __STKOVERFLOW_
write_at_00bc:
    {noimm8s} mov edi, 0x200
    {noimm8s} cmp edx, 0x230
    jae write_at_00ce
    {noimm8s} mov edi, 0x80
write_at_00ce:
    lea eax, [edi + 3]
    xor edx, edx
    and al, 0xfc
    xor esi, esi
    sub esp, eax
    mov eax, esp
    mov dword ptr [ebp - 4], edx
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x20]
    mov dword ptr [ebp - 0x18], edx
    mov dword ptr [ebp - 8], eax
write_at_00ea:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [ebp - 0x24]
    {disp32} jae write_at_0195
    mov edx, dword ptr [ebp - 8]
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0xa
    jne write_at_014a
    mov eax, dword ptr [ebp - 0x10]
    mov byte ptr [esi + eax], 0xd
    inc esi
    cmp esi, edi
    jne write_at_014a
    mov ebx, dword ptr [ebp - 0x1c]
    mov ecx, edi
    mov edx, eax
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [ebp - 0xc], eax
    test eax, eax
    {disp32} jl write_at_005e
    cmp eax, edi
    je write_at_0142
write_at_012e:
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov eax, dword ptr [ebp - 0x18]
    add eax, esi
    {disp32} jmp write_at_01ce
write_at_0142:
    mov eax, dword ptr [ebp - 4]
    xor esi, edi
    mov dword ptr [ebp - 0x18], eax
write_at_014a:
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp - 8]
    mov ebx, dword ptr [ebp - 8]
    mov ecx, dword ptr [ebp - 4]
    inc ebx
    inc ecx
    mov dl, byte ptr [edx]
    mov dword ptr [ebp - 8], ebx
    mov byte ptr [esi + eax], dl
    inc esi
    mov dword ptr [ebp - 4], ecx
    cmp esi, edi
    jne write_at_00ea
    mov ebx, dword ptr [ebp - 0x1c]
    mov ecx, edi
    mov edx, eax
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov dword ptr [ebp - 0xc], eax
    test eax, eax
    {disp32} jl write_at_005e
    cmp eax, edi
    jne write_at_012e
    mov eax, dword ptr [ebp - 4]
    xor esi, edi
    mov dword ptr [ebp - 0x18], eax
    {disp32} jmp write_at_00ea
write_at_0195:
    test esi, esi
    je write_at_01cb
    mov edx, dword ptr [ebp - 0x10]
    mov ebx, dword ptr [ebp - 0x1c]
    mov ecx, esi
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edi, eax
    mov dword ptr [ebp - 0xc], eax
    test eax, eax
    {disp32} jl write_at_005e
    cmp eax, esi
    je write_at_01cb
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov eax, dword ptr [ebp - 0x18]
    add eax, edi
    jmp write_at_01ce
write_at_01cb:
    mov eax, dword ptr [ebp - 0x24]
write_at_01ce:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
