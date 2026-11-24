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
    mov eax, ebx
    test edx, edx
    jge ftos_at_001f
    mov dh, 0x2d
    neg esi
    mov byte ptr [esp], dh
    jmp ftos_at_0023
ftos_at_001f:
    mov byte ptr [esp], 0x2b
ftos_at_0023:
    {noimm8s} mov ebx, 0x64
    {noimm8s} mov edx, 3
    cmp esi, ebx
    jge ftos_at_0046
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 2
    cmp esi, ebx
    jge ftos_at_0046
    {noimm8s} mov edx, 1
    mov ebx, edx
ftos_at_0046:
    test eax, eax
    jne ftos_at_0056
    {noimm8s} mov eax, 2
    cmp edx, 3
    jne ftos_at_0056
    mov eax, edx
ftos_at_0056:
    lea ebp, [eax + 1]
    cmp ebp, ecx
    jg ftos_at_00a4
    cmp edx, eax
    jg ftos_at_00a1
    mov cl, byte ptr [esp]
    mov byte ptr [edi], cl
ftos_at_0066:
    inc edi
    cmp eax, edx
    jle ftos_at_0071
    dec eax
    mov byte ptr [edi], 0x30
    jmp ftos_at_0066
ftos_at_0071:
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
    jne ftos_at_0071
    jmp ftos_at_00a4
ftos_at_00a1:
    lea ebp, [edx + 1]
ftos_at_00a4:
    mov eax, ebp
    add esp, 4
    pop ebp
    pop edi
ftos_at_00ab:
    pop esi
    ret
DoFFormat_:
    push esi
    mov esi, ebx
    test ecx, ecx
    jne ftos_at_00c2
    test ebx, ebx
    jg ftos_at_00c2
    mov byte ptr [eax], 0x30
    inc eax
    mov byte ptr [eax], 0x2e
    inc eax
    pop esi
    ret
ftos_at_00c2:
    test esi, esi
    jle ftos_at_00d3
    mov bl, byte ptr [edx]
    test bl, bl
    je ftos_at_00d3
    inc edx
    dec esi
    mov byte ptr [eax], bl
    inc eax
    jmp ftos_at_00c2
ftos_at_00d3:
    test esi, esi
    jle ftos_at_00e0
ftos_at_00d7:
    dec esi
    mov byte ptr [eax], 0x30
    inc eax
    test esi, esi
    jg ftos_at_00d7
ftos_at_00e0:
    mov byte ptr [eax], 0x2e
    inc eax
    test ecx, ecx
    jle ftos_at_00f4
ftos_at_00e8:
    test esi, esi
    je ftos_at_00f4
    inc esi
    mov byte ptr [eax], 0x30
    inc eax
    dec ecx
    jne ftos_at_00e8
ftos_at_00f4:
    test ecx, ecx
    jle ftos_at_00ab
ftos_at_00f8:
    mov bh, byte ptr [edx]
    test bh, bh
    je ftos_at_0105
    inc edx
    mov byte ptr [eax], bh
    inc eax
    dec ecx
    jne ftos_at_00f8
ftos_at_0105:
    test ecx, ecx
    je ftos_at_00ab
    dec ecx
    mov byte ptr [eax], 0x30
    inc eax
    jmp ftos_at_0105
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
    je ftos_at_0173
    mov dword ptr [ebp - 0x14], edi
    mov al, byte ptr [eax + 1]
    lea edx, [ebx + edi]
    mov byte ptr [ebp - 0x10], al
    lea eax, [esi + edi]
ftos_at_0130:
    dec eax
    dec edx
    mov cl, byte ptr [eax]
    dec esi
    mov byte ptr [edx], cl
    mov ecx, dword ptr [ebp - 0x14]
    dec ebx
    cmp eax, ecx
    jne ftos_at_0130
    mov ah, byte ptr [edi]
    cmp ah, 0x2e
    jne ftos_at_014d
    dec ebx
    mov byte ptr [edi + ebx], 0x30
    jmp ftos_at_0167
ftos_at_014d:
    cmp ah, 0x2b
    je ftos_at_0157
    cmp ah, 0x2d
    jne ftos_at_0167
ftos_at_0157:
    cmp byte ptr [ebp - 0x10], 0x2e
    jne ftos_at_0167
    mov byte ptr [edi + ebx], 0x30
    dec ebx
    mov dl, byte ptr [edi]
    mov byte ptr [edi + ebx], dl
ftos_at_0167:
    {noimm8s} mov edx, 0x20
    mov eax, edi
    call memset_
ftos_at_0173:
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
    sub esp, 0x3c
    mov edi, dword ptr [ebp + 8]
    mov dword ptr [ebp - 0x14], eax
    mov byte ptr [ebp - 0x10], cl
    lea eax, [ebp - 0x44]
    push eax
    mov ecx, dword ptr [edx + 4]
    push ecx
    mov esi, dword ptr [edx]
    push esi
    call __Nan_Inf_
    test eax, eax
    je ftos_at_01bc
    mov eax, dword ptr [ebp - 0x14]
    xor esi, esi
    jmp ftos_at_01af
ftos_at_01a7:
    cmp esi, edi
    jge ftos_at_01ad
    mov byte ptr [eax], ch
ftos_at_01ad:
    inc eax
    inc esi
ftos_at_01af:
    mov ch, byte ptr [esi + ebp - 0x44]
    test ch, ch
    jne ftos_at_01a7
    {disp32} jmp ftos_at_0382
ftos_at_01bc:
    mov al, byte ptr [ebp + 0x18]
    mov byte ptr [ebp - 0xc], al
    cmp al, 0x47
    {disp32} jne ftos_at_0240
    fld qword ptr [edx]
    fabs
    fstp qword ptr [ebp - 0x30]
    mov eax, dword ptr [ebp - 0x2c]
    mov ecx, dword ptr [ebp - 0x30]
    {noimm8s} test eax, 0x7fffffff
    jne ftos_at_01e2
    test ecx, ecx
    je ftos_at_0236
ftos_at_01e2:
    fld qword ptr [ebp - 0x30]
    fldlg2
    fxch st(1)
    fyl2x
    fstp qword ptr [ebp - 0x30]
    mov eax, dword ptr [ebp - 0x2c]
    push eax
    mov ecx, dword ptr [ebp - 0x30]
    push ecx
    call floor_
    call __CHP
    fistp dword ptr [ebp - 0x18]
    mov esi, dword ptr [ebp - 0x18]
    cmp esi, -4
    jl ftos_at_020f
    cmp ebx, esi
    jg ftos_at_0215
ftos_at_020f:
    mov byte ptr [ebp - 0xc], 0x45
    jmp ftos_at_0240
ftos_at_0215:
    fldz
    fcomp qword ptr [ebp - 0x30]
    fnstsw ax
    sahf
    ja ftos_at_0225
    lea ecx, [esi + 1]
    mov dword ptr [ebp - 0x18], ecx
ftos_at_0225:
    mov esi, dword ptr [ebp - 0x18]
    xor eax, eax
    mov ch, 0x46
    mov dword ptr [ebp + 0xc], eax
    mov byte ptr [ebp - 0xc], ch
    sub ebx, esi
    jmp ftos_at_0240
ftos_at_0236:
    xor esi, esi
    mov cl, 0x46
    mov dword ptr [ebp + 0xc], esi
    mov byte ptr [ebp - 0xc], cl
ftos_at_0240:
    cmp byte ptr [ebp - 0xc], 0x45
    jne ftos_at_026c
    mov eax, ebx
    mov ecx, dword ptr [ebp + 0xc]
    neg eax
    cmp eax, ecx
    jge ftos_at_0258
    lea eax, [ebx + 2]
    cmp eax, ecx
    jg ftos_at_026c
ftos_at_0258:
    mov eax, dword ptr [ebp - 0x14]
    {noimm8s} mov edx, 0x2a
    mov ebx, edi
    call memset_
    {disp32} jmp ftos_at_0396
ftos_at_026c:
    mov al, byte ptr [ebp + 0x18]
    mov ecx, ebx
    cmp al, 0x45
    jne ftos_at_0286
    mov eax, dword ptr [ebp + 0xc]
    test eax, eax
    jle ftos_at_0281
    lea ecx, [ebx + 1]
    jmp ftos_at_0286
ftos_at_0281:
    jge ftos_at_0286
    lea ecx, [eax + ebx]
ftos_at_0286:
    mov eax, dword ptr [edx]
    mov dword ptr [ebp - 0x28], eax
    mov eax, dword ptr [edx + 4]
    mov edx, dword ptr [ebp - 0x28]
    mov dword ptr [ebp - 0x24], eax
    {noimm8s} test eax, 0x7fffffff
    jne ftos_at_029f
    test edx, edx
    je ftos_at_02bd
ftos_at_029f:
    cmp byte ptr [ebp - 0xc], 0x45
    je ftos_at_02bd
    mov ebx, dword ptr [ebp + 0xc]
    test ebx, ebx
    je ftos_at_02bd
    push ebx
    mov eax, dword ptr [ebp - 0x24]
    push eax
    mov edx, dword ptr [ebp - 0x28]
    push edx
    call _Scale10V_
    fstp qword ptr [ebp - 0x28]
ftos_at_02bd:
    lea eax, [ebp - 0x44]
    push eax
    xor eax, eax
    mov al, byte ptr [ebp - 0xc]
    push eax
    lea eax, [ebp - 0x20]
    push eax
    lea eax, [ebp - 0x1c]
    push eax
    push ecx
    mov ebx, dword ptr [ebp - 0x24]
    push ebx
    mov esi, dword ptr [ebp - 0x28]
    push esi
    mov edx, dword ptr [ebp - 0x14]
    call __cvt_
    mov ebx, dword ptr [ebp - 0x20]
    lea eax, [edx + 1]
    test ebx, ebx
    je ftos_at_02ef
    mov byte ptr [edx], 0x2d
    jmp ftos_at_02f8
ftos_at_02ef:
    cmp byte ptr [ebp - 0x10], 0
    je ftos_at_02fa
    mov byte ptr [edx], 0x2b
ftos_at_02f8:
    mov edx, eax
ftos_at_02fa:
    cmp byte ptr [ebp - 0xc], 0x45
    jne ftos_at_0357
    mov ebx, dword ptr [ebp + 0xc]
    mov eax, edx
    lea edx, [ebp - 0x44]
    sub ecx, ebx
    call DoFFormat_
    mov ecx, dword ptr [ebp - 0x14]
    mov esi, eax
    mov ebx, eax
    sub esi, ecx
    mov cl, byte ptr [ebp + 0x14]
    mov edx, eax
    test cl, cl
    je ftos_at_032b
    cmp esi, edi
    jge ftos_at_032b
    lea edx, [eax + 1]
    inc esi
    mov byte ptr [eax], cl
ftos_at_032b:
    mov eax, dword ptr [ebp - 0x24]
    mov ebx, dword ptr [ebp - 0x28]
    {noimm8s} test eax, 0x7fffffff
    jne ftos_at_033c
    test ebx, ebx
    je ftos_at_0342
ftos_at_033c:
    mov eax, dword ptr [ebp + 0xc]
    sub dword ptr [ebp - 0x1c], eax
ftos_at_0342:
    mov ebx, dword ptr [ebp + 0x10]
    mov ecx, edi
    mov eax, edx
    mov edx, dword ptr [ebp - 0x1c]
    sub ecx, esi
    call DoEFormat_
    add esi, eax
    jmp ftos_at_0382
ftos_at_0357:
    mov esi, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp - 0x1c]
    mov ebx, edx
    inc eax
    sub ebx, esi
    add eax, ecx
    add eax, ebx
    cmp edi, eax
    jge ftos_at_036f
    lea esi, [edi + 1]
    jmp ftos_at_0382
ftos_at_036f:
    mov ebx, dword ptr [ebp - 0x1c]
    mov eax, edx
    lea edx, [ebp - 0x44]
    call DoFFormat_
    mov edx, esi
    mov esi, eax
    sub esi, edx
ftos_at_0382:
    cmp esi, edi
    {disp32} jg ftos_at_0258
    mov eax, dword ptr [ebp - 0x14]
    mov edx, esi
    mov ebx, edi
    call AdjField_
ftos_at_0396:
    lea esp, [ebp - 8]
    pop edi
    pop esi
    pop ebp
    {noimm8s} ret 0x14
ps_module_end:
