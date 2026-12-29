# Reconstructed mono.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
MonoClear_:
    push ebx
    push edx
    cmp dword ptr [_fMonoOpen], 0
    je mono_at_002d
    {noimm8s} mov ebx, 0x720
    {noimm8s} mov edx, 0x780
    {noimm8s} mov eax, 0xb00a0
    call CAFill_
    xor ebx, ebx
    mov dword ptr [_colCur], ebx
    mov dword ptr [_rowCur], ebx
mono_at_002d:
    pop edx
    pop ebx
    ret
MonoInUse_:
    xor eax, eax
    ret
MonoClose_:
    push ebx
    cmp dword ptr [_fMonoOpen], 0
    jne mono_at_0041
    xor eax, eax
    pop ebx
    ret
mono_at_0041:
    xor ebx, ebx
    {noimm8s} mov eax, 1
    mov dword ptr [_fMonoOpen], ebx
    pop ebx
    ret
MonoOut_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x104
    cmp dword ptr [_fMonoOpen], 0
    jne mono_at_006c
    xor eax, eax
    {disp32} jmp mono_at_0259
mono_at_006c:
    mov edx, dword ptr [_rowCur]
    inc edx
    mov eax, edx
    shl eax, 2
    add eax, edx
    mov ebx, dword ptr [_colCur]
    shl eax, 4
    add eax, ebx
    add eax, eax
    lea ecx, [eax + 0xb0000]
    mov edx, dword ptr [esp + 0x120]
    lea eax, [esp + 0x124]
    lea ebx, [esp + 0x100]
    mov dword ptr [esp + 0x100], eax
    mov eax, esp
    xor esi, esi
    call vsprintf_
    mov eax, esp
    mov dword ptr [esp + 0x100], esi
    mov dword ptr [esp + 0x120], eax
    {disp32} jmp mono_at_0141
mono_at_00c7:
    cmp al, 0xa
    {disp32} je mono_at_0191
    {disp32} jmp mono_at_0178
mono_at_00d4:
    cmp al, 7
    {disp32} jb mono_at_0178
    jbe mono_at_0141
    mov edi, dword ptr [_colCur]
    test edi, edi
    jle mono_at_0141
    lea ebp, [edi - 1]
    sub ecx, 2
    mov dword ptr [_colCur], ebp
    mov byte ptr [ecx], 0x20
    mov byte ptr [ecx + 1], 7
    jmp mono_at_0141
mono_at_00fd:
    mov eax, dword ptr [_colCur]
    mov edx, eax
    {noimm8s} mov ebx, 8
    sar edx, 0x1f
    idiv ebx
    mov eax, ebx
    sub eax, edx
    mov esi, dword ptr [_colCur]
    lea edx, [eax + eax]
    add esi, eax
    add ecx, edx
    mov dword ptr [_colCur], esi
    jmp mono_at_0141
mono_at_0127:
    mov ecx, dword ptr [_rowCur]
    inc ecx
    imul ecx, ecx, 0x50
    xor ebx, ebx
    add ecx, ecx
    mov dword ptr [_colCur], ebx
mono_at_013b:
    {noimm8s} add ecx, 0xb0000
mono_at_0141:
    mov eax, dword ptr [esp + 0x120]
    lea edi, [eax + 1]
    mov dword ptr [esp + 0x120], edi
    mov al, byte ptr [eax]
    test al, al
    {disp32} je mono_at_0254
    cmp al, 9
    {disp32} jb mono_at_00d4
    jbe mono_at_00fd
    cmp al, 0xd
    {disp32} jb mono_at_00c7
    jbe mono_at_0127
    cmp al, 0x1b
    {disp32} je mono_at_01f5
mono_at_0178:
    mov byte ptr [ecx + 1], 7
    mov byte ptr [ecx], al
    mov eax, dword ptr [_colCur]
    inc eax
    add ecx, 2
    mov dword ptr [_colCur], eax
    cmp eax, 0x50
    jl mono_at_0141
mono_at_0191:
    mov ecx, dword ptr [_rowCur]
    xor ebx, ebx
    inc ecx
    mov dword ptr [_colCur], ebx
    mov dword ptr [_rowCur], ecx
    cmp ecx, 0x18
    jl mono_at_01de
    {noimm8s} mov ebx, 0x730
    {noimm8s} mov edx, 0xb0140
    {noimm8s} mov eax, 0xb00a0
    call CACopy_
    {noimm8s} mov ebx, 0x720
    {noimm8s} mov edx, 0x50
    {noimm8s} mov eax, 0xb0f00
    {noimm8s} mov edi, 0x17
    call CAFill_
    mov dword ptr [_rowCur], edi
mono_at_01de:
    mov ecx, dword ptr [_rowCur]
    inc ecx
    imul ecx, ecx, 0x50
    add ecx, dword ptr [_colCur]
    add ecx, ecx
    {disp32} jmp mono_at_013b
mono_at_01f5:
    movsx eax, byte ptr [edi + 1]
    cmp eax, 0x5b
    {disp32} jne mono_at_0141
    movsx eax, byte ptr [edi + 2]
    cmp eax, 0x32
    {disp32} jne mono_at_0141
    movsx eax, byte ptr [edi + 3]
    cmp eax, 0x4a
    {disp32} jne mono_at_0141
    {noimm8s} mov ebx, 0x720
    {noimm8s} mov edx, 0x780
    {noimm8s} mov eax, 0xb00a0
    call CAFill_
    xor ebp, ebp
    mov edx, dword ptr [esp + 0x120]
    mov dword ptr [_colCur], ebp
    add edx, 3
    mov dword ptr [_rowCur], ebp
    mov dword ptr [esp + 0x120], edx
    {disp32} jmp mono_at_0141
mono_at_0254:
    {noimm8s} mov eax, 1
mono_at_0259:
    {noimm8s} add esp, 0x104
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CACopy_:
    {noimm8s} and ebx, 0xffff
    add ebx, ebx
    {disp32} jmp memcpy_
CAFill_:
    push ecx
    mov ecx, edx
    mov edx, ebx
    xor ebx, ebx
    mov bx, cx
    add ebx, ebx
    {noimm8s} and edx, 0xffff
    call memset_
    pop ecx
    ret
MonoQuery_:
    {noimm8s} mov eax, 1
    ret
ps_module_end:
