# External alias IF_DLOG10 names Watcom intrinsic IF@DLOG10.
# Reconstructed ftos module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_SetMaxPrec_:
    mov dword ptr [_MaxPrec], eax
    ret
DoEFormat_:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    mov esi, edx
    mov dword ptr [esp], ecx
    mov eax, ebx
    test edx, edx
    jge ftos_at_001f
    mov cl, 0x2d
    neg esi
    jmp ftos_at_0021
ftos_at_001f:
    mov cl, 0x2b
ftos_at_0021:
    {noimm8s} mov ebx, 0x64
    {noimm8s} mov edx, 3
    cmp esi, ebx
    jge ftos_at_0044
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 2
    cmp esi, ebx
    jge ftos_at_0044
    {noimm8s} mov edx, 1
    mov ebx, edx
ftos_at_0044:
    test eax, eax
    jne ftos_at_0054
    {noimm8s} mov eax, 2
    cmp edx, 3
    jne ftos_at_0054
    mov eax, edx
ftos_at_0054:
    lea ebp, [eax + 1]
    cmp ebp, dword ptr [esp]
    jg ftos_at_00a0
    cmp edx, eax
    jg ftos_at_009d
    mov byte ptr [edi], cl
ftos_at_0062:
    inc edi
    cmp eax, edx
    jle ftos_at_006d
    dec eax
    mov byte ptr [edi], 0x30
    jmp ftos_at_0062
ftos_at_006d:
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ebx
    mov edx, esi
    add eax, 0x30
    sar edx, 0x1f
    mov byte ptr [edi], al
    mov eax, esi
    idiv ebx
    mov esi, edx
    mov eax, ebx
    mov edx, ebx
    {noimm8s} mov ebx, 0xa
    sar edx, 0x1f
    idiv ebx
    inc edi
    mov ebx, eax
    test eax, eax
    jne ftos_at_006d
    jmp ftos_at_00a0
ftos_at_009d:
    lea ebp, [edx + 1]
ftos_at_00a0:
    mov eax, ebp
    add esp, 4
    pop ebp
    pop edi
ftos_at_00a7:
    pop esi
    ret
DoFFormat_:
    push esi
    mov esi, ebx
    test ecx, ecx
    jne ftos_at_00be
    test ebx, ebx
    jg ftos_at_00be
    mov byte ptr [eax], 0x30
    inc eax
    mov byte ptr [eax], 0x2e
    inc eax
    pop esi
    ret
ftos_at_00be:
    test esi, esi
    jle ftos_at_00cf
    mov bl, byte ptr [edx]
    test bl, bl
    je ftos_at_00cf
    inc edx
    dec esi
    mov byte ptr [eax], bl
    inc eax
    jmp ftos_at_00be
ftos_at_00cf:
    test esi, esi
    jle ftos_at_00dc
ftos_at_00d3:
    dec esi
    mov byte ptr [eax], 0x30
    inc eax
    test esi, esi
    jg ftos_at_00d3
ftos_at_00dc:
    mov byte ptr [eax], 0x2e
    inc eax
    test ecx, ecx
    jle ftos_at_00f0
ftos_at_00e4:
    test esi, esi
    je ftos_at_00f0
    inc esi
    mov byte ptr [eax], 0x30
    inc eax
    dec ecx
    jne ftos_at_00e4
ftos_at_00f0:
    test ecx, ecx
    jle ftos_at_00a7
ftos_at_00f4:
    mov bh, byte ptr [edx]
    test bh, bh
    je ftos_at_0101
    inc edx
    mov byte ptr [eax], bh
    inc eax
    dec ecx
    jne ftos_at_00f4
ftos_at_0101:
    test ecx, ecx
    je ftos_at_00a7
    dec ecx
    mov byte ptr [eax], 0x30
    inc eax
    jmp ftos_at_0101
AdjField_:
    push ebp
    mov ebp, esp
    push ecx
    push esi
    push edi
    sub esp, 8
    mov edi, eax
    mov esi, edx
    cmp edx, ebx
    je ftos_at_0175
    mov dword ptr [ebp - 0x14], edi
    mov al, byte ptr [eax + 1]
    lea edx, [ebx + edi]
    mov byte ptr [ebp - 0x10], al
    lea eax, [esi + edi]
ftos_at_012c:
    dec eax
    dec edx
    mov cl, byte ptr [eax]
    dec esi
    mov byte ptr [edx], cl
    mov ecx, dword ptr [ebp - 0x14]
    dec ebx
    cmp eax, ecx
    jne ftos_at_012c
    xor eax, ecx
    mov al, byte ptr [edi]
    cmp eax, 0x2e
    jne ftos_at_014b
    dec ebx
    mov byte ptr [edi + ebx], 0x30
    jmp ftos_at_0169
ftos_at_014b:
    cmp eax, 0x2b
    je ftos_at_0155
    cmp eax, 0x2d
    jne ftos_at_0169
ftos_at_0155:
    xor eax, eax
    mov al, byte ptr [ebp - 0x10]
    cmp eax, 0x2e
    jne ftos_at_0169
    mov byte ptr [edi + ebx], 0x30
    dec ebx
    mov dl, byte ptr [edi]
    mov byte ptr [edi + ebx], dl
ftos_at_0169:
    {noimm8s} mov edx, 0x20
    mov eax, edi
    call memset_
ftos_at_0175:
    lea esp, [ebp - 0xc]
    pop edi
    pop esi
    pop ecx
    pop ebp
    ret
_FtoS_:
    push ebp
    mov ebp, esp
    push esi
    push edi
    sub esp, 0x40
    mov edi, dword ptr [ebp + 8]
    mov dword ptr [ebp - 0x1c], eax
    mov byte ptr [ebp - 0xc], cl
    lea eax, [ebp - 0x48]
    push eax
    mov ecx, dword ptr [edx + 4]
    push ecx
    mov esi, dword ptr [edx]
    push esi
    call __Nan_Inf_
    test eax, eax
    je ftos_at_01be
    mov eax, dword ptr [ebp - 0x1c]
    xor esi, esi
    jmp ftos_at_01b1
ftos_at_01a9:
    cmp esi, edi
    jge ftos_at_01af
    mov byte ptr [eax], bl
ftos_at_01af:
    inc eax
    inc esi
ftos_at_01b1:
    mov bl, byte ptr [esi + ebp - 0x48]
    test bl, bl
    jne ftos_at_01a9
    {disp32} jmp ftos_at_03ab
ftos_at_01be:
    mov al, byte ptr [ebp + 0x18]
    mov byte ptr [ebp - 0x10], al
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    cmp eax, 0x47
    {disp32} jne ftos_at_0247
    fld qword ptr [edx]
    fabs
    fstp qword ptr [ebp - 0x2c]
    mov eax, dword ptr [ebp - 0x28]
    mov ecx, dword ptr [ebp - 0x2c]
    {noimm8s} test eax, 0x7fffffff
    jne ftos_at_01ea
    test ecx, ecx
    je ftos_at_023d
ftos_at_01ea:
    fld qword ptr [ebp - 0x2c]
    call IF_DLOG10
    fstp qword ptr [ebp - 0x2c]
    mov eax, dword ptr [ebp - 0x28]
    push eax
    mov ecx, dword ptr [ebp - 0x2c]
    push ecx
    call floor_
    call __CHP
    fistp dword ptr [ebp - 0x18]
    mov esi, dword ptr [ebp - 0x18]
    cmp esi, -4
    jl ftos_at_0216
    cmp ebx, esi
    jg ftos_at_021c
ftos_at_0216:
    mov byte ptr [ebp - 0x10], 0x45
    jmp ftos_at_0247
ftos_at_021c:
    fldz
    fcomp qword ptr [ebp - 0x2c]
    fnstsw ax
    sahf
    ja ftos_at_022c
    lea ecx, [esi + 1]
    mov dword ptr [ebp - 0x18], ecx
ftos_at_022c:
    mov esi, dword ptr [ebp - 0x18]
    xor eax, eax
    mov cl, 0x46
    mov dword ptr [ebp + 0xc], eax
    mov byte ptr [ebp - 0x10], cl
    sub ebx, esi
    jmp ftos_at_0247
ftos_at_023d:
    xor esi, esi
    mov ah, 0x46
    mov dword ptr [ebp + 0xc], esi
    mov byte ptr [ebp - 0x10], ah
ftos_at_0247:
    xor eax, eax
    mov al, byte ptr [ebp - 0x10]
    cmp eax, 0x45
    jne ftos_at_0277
    mov eax, ebx
    mov ecx, dword ptr [ebp + 0xc]
    neg eax
    cmp eax, ecx
    jge ftos_at_0263
    lea eax, [ebx + 2]
    cmp eax, ecx
    jg ftos_at_0277
ftos_at_0263:
    {noimm8s} mov edx, 0x2a
    mov eax, dword ptr [ebp - 0x1c]
    mov ebx, edi
    call memset_
    {disp32} jmp ftos_at_03bf
ftos_at_0277:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov ecx, ebx
    cmp eax, 0x45
    jne ftos_at_0294
    mov eax, dword ptr [ebp + 0xc]
    test eax, eax
    jle ftos_at_028f
    lea ecx, [ebx + 1]
    jmp ftos_at_0294
ftos_at_028f:
    jge ftos_at_0294
    lea ecx, [eax + ebx]
ftos_at_0294:
    mov eax, dword ptr [edx]
    mov dword ptr [ebp - 0x34], eax
    mov eax, dword ptr [edx + 4]
    mov edx, dword ptr [ebp - 0x34]
    mov dword ptr [ebp - 0x30], eax
    {noimm8s} test eax, 0x7fffffff
    jne ftos_at_02ad
    test edx, edx
    je ftos_at_02cf
ftos_at_02ad:
    xor eax, eax
    mov al, byte ptr [ebp - 0x10]
    cmp eax, 0x45
    je ftos_at_02cf
    mov ebx, dword ptr [ebp + 0xc]
    test ebx, ebx
    je ftos_at_02cf
    push ebx
    mov eax, dword ptr [ebp - 0x30]
    push eax
    mov edx, dword ptr [ebp - 0x34]
    push edx
    call _Scale10V_
    fstp qword ptr [ebp - 0x34]
ftos_at_02cf:
    lea eax, [ebp - 0x48]
    push eax
    xor eax, eax
    mov al, byte ptr [ebp - 0x10]
    push eax
    lea eax, [ebp - 0x20]
    push eax
    lea eax, [ebp - 0x24]
    push eax
    push ecx
    mov ebx, dword ptr [ebp - 0x30]
    push ebx
    mov esi, dword ptr [ebp - 0x34]
    push esi
    call __cvt_
    mov eax, dword ptr [ebp - 0x1c]
    mov edx, dword ptr [ebp - 0x20]
    mov dword ptr [ebp - 0x14], eax
    inc eax
    test edx, edx
    je ftos_at_0308
    mov edx, dword ptr [ebp - 0x1c]
    mov dword ptr [ebp - 0x14], eax
    mov byte ptr [edx], 0x2d
    jmp ftos_at_0317
ftos_at_0308:
    cmp byte ptr [ebp - 0xc], 0
    je ftos_at_0317
    mov edx, dword ptr [ebp - 0x1c]
    mov dword ptr [ebp - 0x14], eax
    mov byte ptr [edx], 0x2b
ftos_at_0317:
    xor eax, eax
    mov al, byte ptr [ebp - 0x10]
    cmp eax, 0x45
    jne ftos_at_037d
    mov esi, dword ptr [ebp + 0xc]
    lea edx, [ebp - 0x48]
    mov eax, dword ptr [ebp - 0x14]
    mov ebx, esi
    sub ecx, esi
    call DoFFormat_
    mov edx, dword ptr [ebp - 0x1c]
    mov esi, eax
    sub esi, edx
    mov dh, byte ptr [ebp + 0x14]
    mov dword ptr [ebp - 0x14], eax
    test dh, dh
    je ftos_at_034f
    cmp esi, edi
    jge ftos_at_034f
    mov byte ptr [eax], dh
    inc eax
    inc esi
    mov dword ptr [ebp - 0x14], eax
ftos_at_034f:
    mov ebx, dword ptr [ebp - 0x30]
    mov ecx, dword ptr [ebp - 0x34]
    {noimm8s} test ebx, 0x7fffffff
    jne ftos_at_0361
    test ecx, ecx
    je ftos_at_0367
ftos_at_0361:
    mov eax, dword ptr [ebp + 0xc]
    sub dword ptr [ebp - 0x24], eax
ftos_at_0367:
    mov ebx, dword ptr [ebp + 0x10]
    mov edx, dword ptr [ebp - 0x24]
    mov ecx, edi
    mov eax, dword ptr [ebp - 0x14]
    sub ecx, esi
    call DoEFormat_
    add esi, eax
    jmp ftos_at_03ab
ftos_at_037d:
    mov eax, dword ptr [ebp - 0x14]
    mov edx, dword ptr [ebp - 0x24]
    mov ebx, dword ptr [ebp - 0x1c]
    inc edx
    sub eax, ebx
    add edx, ecx
    add eax, edx
    cmp edi, eax
    jge ftos_at_0396
    lea esi, [edi + 1]
    jmp ftos_at_03ab
ftos_at_0396:
    mov ebx, dword ptr [ebp - 0x24]
    lea edx, [ebp - 0x48]
    mov eax, dword ptr [ebp - 0x14]
    call DoFFormat_
    mov ecx, dword ptr [ebp - 0x1c]
    mov esi, eax
    sub esi, ecx
ftos_at_03ab:
    cmp esi, edi
    {disp32} jg ftos_at_0263
    mov eax, dword ptr [ebp - 0x1c]
    mov ebx, edi
    mov edx, esi
    call AdjField_
ftos_at_03bf:
    lea esp, [ebp - 8]
    pop edi
    pop esi
    pop ebp
    {noimm8s} ret 0x14
ps_module_end:
