# Reconstructed timeutil module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__leapyear_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    test bl, 3
    jne timeutil_at_0035
    mov edx, eax
    {noimm8s} mov ecx, 0x64
    sar edx, 0x1f
    idiv ecx
    test edx, edx
    je timeutil_at_0023
timeutil_at_001a:
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
timeutil_at_0023:
    {noimm8s} mov ecx, 0x190
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    test edx, edx
    je timeutil_at_001a
timeutil_at_0035:
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
calc_yday_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    mov ebx, eax
    mov ecx, dword ptr [eax + 0x20]
    test ecx, ecx
    {disp32} jne timeutil_at_0108
    lea eax, [edx + 0x76c]
    call __leapyear_
    test eax, eax
    je timeutil_at_0072
    mov eax, dword ptr [ebx + 0x10]
    mov esi, dword ptr [eax*2 + ___dilyr]
    mov eax, dword ptr [eax*2 + ___diyr + 24]
    jmp timeutil_at_0083
timeutil_at_0072:
    mov eax, dword ptr [ebx + 0x10]
    mov esi, dword ptr [eax*2 + ___diyr]
    mov eax, dword ptr [eax*2 + __HugeValue + 38]
timeutil_at_0083:
    sar esi, 0x10
    sar eax, 0x10
    sub esi, eax
    xor edi, edi
    {noimm8s} mov ecx, 1
    mov dword ptr [esp], edi
    mov dword ptr [esp + 4], edi
    mov dword ptr [esp + 8], edi
    mov dword ptr [esp + 0xc], ecx
    mov eax, dword ptr [ebx + 0x10]
    mov dword ptr [esp + 0x10], eax
    mov dword ptr [esp + 0x14], edx
    mov eax, esp
    mov dword ptr [esp + 0x20], edi
    call mktime_
    mov ebp, dword ptr [esp + 0x18]
    mov edx, dword ptr [ebx + 0x18]
    sub edx, ebp
    add edx, 7
    {noimm8s} mov ecx, 7
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov eax, dword ptr [ebx + 0xc]
    cmp eax, 5
    jne timeutil_at_00f6
    lea ecx, [eax - 1]
    mov edi, ecx
    shl edi, 3
    lea eax, [edx + 1]
    sub edi, ecx
    add eax, edi
    cmp eax, esi
    jle timeutil_at_00f2
    mov eax, dword ptr [ebx + 0xc]
    sub eax, 2
    jmp timeutil_at_00f7
timeutil_at_00f2:
    mov eax, ecx
    jmp timeutil_at_00f7
timeutil_at_00f6:
    dec eax
timeutil_at_00f7:
    mov ebx, dword ptr [esp + 0x1c]
    add ebx, edx
    mov edx, eax
    shl eax, 3
    sub eax, edx
    add eax, ebx
    jmp timeutil_at_0117
timeutil_at_0108:
    cmp ecx, 1
    jne timeutil_at_0114
    mov eax, dword ptr [eax + 0x1c]
    sub eax, ecx
    jmp timeutil_at_0117
timeutil_at_0114:
    mov eax, dword ptr [eax + 0x1c]
timeutil_at_0117:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
check_order_:
    push ecx
    push esi
    mov ecx, edx
    mov esi, dword ptr [eax + 0x10]
    cmp esi, dword ptr [edx + 0x10]
    jle timeutil_at_0134
timeutil_at_012c:
    {noimm8s} mov eax, 1
    pop esi
    pop ecx
    ret
timeutil_at_0134:
    cmp esi, dword ptr [ecx + 0x10]
    jl timeutil_at_014f
    mov edx, ebx
    call calc_yday_
    mov esi, eax
    mov edx, ebx
    mov eax, ecx
    call calc_yday_
    cmp esi, eax
    jg timeutil_at_012c
timeutil_at_014f:
    xor eax, eax
    pop esi
    pop ecx
    ret
__isindst_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    mov ecx, eax
    mov eax, dword ptr [_tzname + 4]
    mov dl, byte ptr [eax]
    xor edi, edi
    test dl, dl
    {disp32} je timeutil_at_0408
    {noimm8s} mov edx, OFFSET FLAT:___end_dst
    {noimm8s} mov eax, OFFSET FLAT:___start_dst
    mov ebx, dword ptr [ecx + 0x14]
    call check_order_
    mov dword ptr [esp + 0x14], eax
    test eax, eax
    je timeutil_at_0196
    {noimm8s} mov esi, OFFSET FLAT:___end_dst
    {noimm8s} mov ebx, OFFSET FLAT:___start_dst
    jmp timeutil_at_01a0
timeutil_at_0196:
    {noimm8s} mov esi, OFFSET FLAT:___start_dst
    {noimm8s} mov ebx, OFFSET FLAT:___end_dst
timeutil_at_01a0:
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    mov ebp, dword ptr [ecx + 0x10]
    call __leapyear_
    mov edx, eax
    {disp8} lea eax, [ebp + ebp]
    test edx, edx
    je timeutil_at_01c8
    mov edx, dword ptr [eax + ___dilyr]
    mov eax, dword ptr [eax + ___diyr + 24]
    jmp timeutil_at_01d4
timeutil_at_01c8:
    mov edx, dword ptr [eax + ___diyr]
    mov eax, dword ptr [eax + __HugeValue + 38]
timeutil_at_01d4:
    sar edx, 0x10
    sar eax, 0x10
    sub edx, eax
    mov dword ptr [esp + 0xc], edx
    xor edx, edx
    mov eax, dword ptr [esi + 0x20]
    mov dword ptr [esp + 0x10], edx
    test eax, eax
    {disp32} jne timeutil_at_02a4
    mov eax, dword ptr [esi + 0x10]
    cmp ebp, eax
    jle timeutil_at_0202
    {noimm8s} mov edi, 1
    {disp32} jmp timeutil_at_02dd
timeutil_at_0202:
    {disp32} jne timeutil_at_02dd
    mov edx, dword ptr [ecx + 0x18]
    mov eax, dword ptr [esi + 0x18]
    add edx, 7
    sub edx, eax
    {noimm8s} mov dword ptr [esp + 0x18], 7
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp + 0x18]
    mov eax, dword ptr [ecx + 0xc]
    sub eax, edx
    mov edx, dword ptr [ecx + 0x18]
    mov dword ptr [esp], eax
    add edx, 6
    sub edx, dword ptr [esi + 0x18]
    {noimm8s} mov dword ptr [esp + 0x18], 7
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp + 0x18]
    mov eax, dword ptr [ecx + 0xc]
    dec eax
    sub eax, edx
    mov edx, dword ptr [esi + 0xc]
    mov dword ptr [esp + 8], eax
    cmp edx, 5
    jne timeutil_at_027d
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp]
    sub eax, 7
    cmp eax, edx
    {disp32} jge timeutil_at_02dd
    mov edx, dword ptr [esp + 8]
    {noimm8s} mov edi, 1
    cmp eax, edx
    {disp32} jl timeutil_at_02dd
    jmp timeutil_at_02d9
timeutil_at_027d:
    lea eax, [edx - 1]
    mov dword ptr [esp + 0x18], eax
    mov edx, dword ptr [esp + 0x18]
    shl eax, 3
    sub eax, edx
    mov edx, dword ptr [esp]
    inc eax
    cmp eax, edx
    jg timeutil_at_02dd
    mov edx, dword ptr [esp + 8]
    {noimm8s} mov edi, 1
    cmp eax, edx
    jle timeutil_at_02dd
    jmp timeutil_at_02d9
timeutil_at_02a4:
    mov edx, dword ptr [esi + 0x1c]
    cmp eax, 1
    jne timeutil_at_02cb
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    call __leapyear_
    test eax, eax
    je timeutil_at_02ca
    mov eax, dword ptr [___diyr + 2]
    sar eax, 0x10
    cmp edx, eax
    jle timeutil_at_02ca
    inc edx
timeutil_at_02ca:
    dec edx
timeutil_at_02cb:
    mov eax, dword ptr [ecx + 0x1c]
    cmp edx, eax
    jg timeutil_at_02dd
    {noimm8s} mov edi, 1
    jne timeutil_at_02dd
timeutil_at_02d9:
    mov dword ptr [esp + 0x10], edi
timeutil_at_02dd:
    cmp dword ptr [esp + 0x10], 0
    je timeutil_at_02fa
    mov edx, esi
    mov eax, ecx
    call time_less_
    test eax, eax
    sete al
    mov edi, eax
    {noimm8s} and edi, 0xff
timeutil_at_02fa:
    test edi, edi
    jne timeutil_at_0311
    mov edx, dword ptr [esp + 0x14]
    test edx, edx
    {disp32} je timeutil_at_0408
    mov edi, edx
    {disp32} jmp timeutil_at_0408
timeutil_at_0311:
    mov eax, dword ptr [ebx + 0x20]
    xor esi, esi
    test eax, eax
    {disp32} jne timeutil_at_03b4
    mov eax, dword ptr [ebx + 0x10]
    cmp ebp, eax
    jle timeutil_at_032c
    xor edi, edi
    {disp32} jmp timeutil_at_03ed
timeutil_at_032c:
    {disp32} jne timeutil_at_03ed
    mov edx, dword ptr [ecx + 0x18]
    mov ebp, dword ptr [ebx + 0x18]
    add edx, 7
    sub edx, ebp
    {noimm8s} mov ebp, 7
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov eax, dword ptr [ecx + 0xc]
    sub eax, edx
    mov edx, dword ptr [ecx + 0x18]
    mov dword ptr [esp + 4], eax
    add edx, 6
    mov eax, dword ptr [ebx + 0x18]
    sub edx, eax
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov eax, dword ptr [ecx + 0xc]
    dec eax
    xor edi, edi
    sub eax, edx
    mov ebp, dword ptr [ebx + 0xc]
    mov edx, eax
    cmp ebp, 5
    jne timeutil_at_0395
    mov eax, dword ptr [esp + 0xc]
    mov ebp, dword ptr [esp + 4]
    sub eax, 7
    cmp eax, ebp
    jl timeutil_at_038f
timeutil_at_0385:
    {noimm8s} mov edi, 1
    {disp32} jmp timeutil_at_03ed
timeutil_at_038f:
    cmp edx, eax
    jg timeutil_at_03ed
    jmp timeutil_at_03e8
timeutil_at_0395:
    lea eax, [ebp - 1]
    mov dword ptr [esp + 0x18], eax
    mov ebp, dword ptr [esp + 0x18]
    shl eax, 3
    sub eax, ebp
    mov ebp, dword ptr [esp + 4]
    inc eax
    cmp eax, ebp
    jg timeutil_at_0385
    cmp edx, eax
    jge timeutil_at_03ed
    jmp timeutil_at_03e8
timeutil_at_03b4:
    mov edx, dword ptr [ebx + 0x1c]
    cmp eax, 1
    jne timeutil_at_03db
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    call __leapyear_
    test eax, eax
    je timeutil_at_03da
    mov eax, dword ptr [___diyr + 2]
    sar eax, 0x10
    cmp edx, eax
    jle timeutil_at_03da
    inc edx
timeutil_at_03da:
    dec edx
timeutil_at_03db:
    mov eax, dword ptr [ecx + 0x1c]
    cmp edx, eax
    jg timeutil_at_03ed
    xor edi, edi
    cmp edx, eax
    jne timeutil_at_03ed
timeutil_at_03e8:
    {noimm8s} mov esi, 1
timeutil_at_03ed:
    test esi, esi
    je timeutil_at_03fc
    mov edx, ebx
    mov eax, ecx
    call time_less_
    mov edi, eax
timeutil_at_03fc:
    mov eax, dword ptr [esp + 0x14]
    test eax, eax
    je timeutil_at_0408
    sub eax, edi
    mov edi, eax
timeutil_at_0408:
    mov eax, edi
    mov dword ptr [ecx + 0x20], edi
    add esp, 0x1c
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
time_less_:
    push ebx
    push ecx
    push esi
    push ebp
    mov ecx, dword ptr [eax + 8]
    mov esi, dword ptr [edx + 8]
    xor ebx, ebx
    cmp ecx, esi
    jl timeutil_at_043b
    jne timeutil_at_0440
    mov ecx, dword ptr [eax + 4]
    mov ebp, dword ptr [edx + 4]
    cmp ecx, ebp
    jl timeutil_at_043b
    jne timeutil_at_0440
    mov eax, dword ptr [eax]
    cmp eax, dword ptr [edx]
    jge timeutil_at_0440
timeutil_at_043b:
    {noimm8s} mov ebx, 1
timeutil_at_0440:
    mov eax, ebx
    pop ebp
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
