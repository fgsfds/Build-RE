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
    push edi
    mov esi, edx
    mov edx, ebx
    call calc_yday_
    mov edi, eax
    mov edx, ebx
    mov eax, esi
    xor ecx, ecx
    call calc_yday_
    cmp edi, eax
    jle timeutil_at_0142
    {noimm8s} mov ecx, 1
timeutil_at_0142:
    mov eax, ecx
    pop edi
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
    {disp32} je timeutil_at_03ec
    {noimm8s} mov eax, OFFSET FLAT:___start_dst
    {noimm8s} mov edx, OFFSET FLAT:___end_dst
    mov ebx, dword ptr [ecx + 0x14]
    call check_order_
    mov dword ptr [esp + 0x10], eax
    test eax, eax
    je timeutil_at_018a
    {noimm8s} mov ebx, OFFSET FLAT:___end_dst
    {noimm8s} mov esi, OFFSET FLAT:___start_dst
    jmp timeutil_at_0194
timeutil_at_018a:
    {noimm8s} mov ebx, OFFSET FLAT:___start_dst
    {noimm8s} mov esi, OFFSET FLAT:___end_dst
timeutil_at_0194:
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    mov ebp, dword ptr [ecx + 0x10]
    call __leapyear_
    mov edx, eax
    {disp8} lea eax, [ebp + ebp]
    test edx, edx
    je timeutil_at_01bc
    mov edx, dword ptr [eax + ___dilyr]
    mov eax, dword ptr [eax + ___diyr + 24]
    jmp timeutil_at_01c8
timeutil_at_01bc:
    mov edx, dword ptr [eax + ___diyr]
    mov eax, dword ptr [eax + __HugeValue + 38]
timeutil_at_01c8:
    sar edx, 0x10
    sar eax, 0x10
    sub edx, eax
    mov dword ptr [esp + 0xc], edx
    xor edx, edx
    mov eax, dword ptr [ebx + 0x20]
    mov dword ptr [esp + 0x14], edx
    test eax, eax
    {disp32} jne timeutil_at_0298
    mov eax, dword ptr [ebx + 0x10]
    cmp ebp, eax
    jle timeutil_at_01f6
    {noimm8s} mov edi, 1
    {disp32} jmp timeutil_at_02d1
timeutil_at_01f6:
    {disp32} jne timeutil_at_02d1
    mov edx, dword ptr [ecx + 0x18]
    mov eax, dword ptr [ebx + 0x18]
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
    sub edx, dword ptr [ebx + 0x18]
    {noimm8s} mov dword ptr [esp + 0x18], 7
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp + 0x18]
    mov eax, dword ptr [ecx + 0xc]
    dec eax
    sub eax, edx
    mov edx, dword ptr [ebx + 0xc]
    mov dword ptr [esp + 8], eax
    cmp edx, 5
    jne timeutil_at_0271
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp]
    sub eax, 7
    cmp eax, edx
    {disp32} jge timeutil_at_02d1
    mov edx, dword ptr [esp + 8]
    {noimm8s} mov edi, 1
    cmp eax, edx
    {disp32} jl timeutil_at_02d1
    jmp timeutil_at_02cd
timeutil_at_0271:
    lea eax, [edx - 1]
    mov dword ptr [esp + 0x18], eax
    mov edx, dword ptr [esp + 0x18]
    shl eax, 3
    sub eax, edx
    mov edx, dword ptr [esp]
    inc eax
    cmp eax, edx
    jg timeutil_at_02d1
    mov edx, dword ptr [esp + 8]
    {noimm8s} mov edi, 1
    cmp eax, edx
    jle timeutil_at_02d1
    jmp timeutil_at_02cd
timeutil_at_0298:
    mov edx, dword ptr [ebx + 0x1c]
    cmp eax, 1
    jne timeutil_at_02bf
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    call __leapyear_
    test eax, eax
    je timeutil_at_02be
    mov eax, dword ptr [___diyr + 2]
    sar eax, 0x10
    cmp edx, eax
    jle timeutil_at_02be
    inc edx
timeutil_at_02be:
    dec edx
timeutil_at_02bf:
    mov eax, dword ptr [ecx + 0x1c]
    cmp edx, eax
    jg timeutil_at_02d1
    {noimm8s} mov edi, 1
    jne timeutil_at_02d1
timeutil_at_02cd:
    mov dword ptr [esp + 0x14], edi
timeutil_at_02d1:
    cmp dword ptr [esp + 0x14], 0
    je timeutil_at_02e9
    mov eax, ecx
    mov edx, ebx
    call time_less_
    test eax, eax
    sete al
    movzx edi, al
timeutil_at_02e9:
    test edi, edi
    jne timeutil_at_0300
    mov esi, dword ptr [esp + 0x10]
    test esi, esi
    {disp32} je timeutil_at_03ec
    mov edi, esi
    {disp32} jmp timeutil_at_03ec
timeutil_at_0300:
    mov eax, dword ptr [esi + 0x20]
    xor ebx, ebx
    test eax, eax
    {disp32} jne timeutil_at_0396
    mov eax, dword ptr [esi + 0x10]
    cmp ebp, eax
    jle timeutil_at_031b
    xor edi, edi
    {disp32} jmp timeutil_at_03cf
timeutil_at_031b:
    {disp32} jne timeutil_at_03cf
    mov edx, dword ptr [ecx + 0x18]
    mov ebp, dword ptr [esi + 0x18]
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
    mov eax, dword ptr [esi + 0x18]
    sub edx, eax
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov ebp, dword ptr [ecx + 0xc]
    dec ebp
    sub ebp, edx
    mov edx, dword ptr [esi + 0xc]
    xor edi, edi
    cmp edx, 5
    jne timeutil_at_037f
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 4]
    sub eax, 7
    cmp eax, edx
    jl timeutil_at_0379
timeutil_at_0372:
    {noimm8s} mov edi, 1
    jmp timeutil_at_03cf
timeutil_at_0379:
    cmp ebp, eax
    jg timeutil_at_03cf
    jmp timeutil_at_03ca
timeutil_at_037f:
    dec edx
    mov eax, edx
    shl eax, 3
    sub eax, edx
    mov edx, dword ptr [esp + 4]
    inc eax
    cmp eax, edx
    jg timeutil_at_0372
    cmp ebp, eax
    jge timeutil_at_03cf
    jmp timeutil_at_03ca
timeutil_at_0396:
    mov edx, dword ptr [esi + 0x1c]
    cmp eax, 1
    jne timeutil_at_03bd
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} add eax, 0x76c
    call __leapyear_
    test eax, eax
    je timeutil_at_03bc
    mov eax, dword ptr [___diyr + 2]
    sar eax, 0x10
    cmp edx, eax
    jle timeutil_at_03bc
    inc edx
timeutil_at_03bc:
    dec edx
timeutil_at_03bd:
    mov eax, dword ptr [ecx + 0x1c]
    cmp edx, eax
    jg timeutil_at_03cf
    xor edi, edi
    cmp edx, eax
    jne timeutil_at_03cf
timeutil_at_03ca:
    {noimm8s} mov ebx, 1
timeutil_at_03cf:
    test ebx, ebx
    je timeutil_at_03de
    mov eax, ecx
    mov edx, esi
    call time_less_
    mov edi, eax
timeutil_at_03de:
    mov ebx, dword ptr [esp + 0x10]
    test ebx, ebx
    je timeutil_at_03ec
    mov eax, ebx
    sub eax, edi
    mov edi, eax
timeutil_at_03ec:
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
    jl timeutil_at_041f
    jne timeutil_at_0424
    mov ecx, dword ptr [eax + 4]
    mov ebp, dword ptr [edx + 4]
    cmp ecx, ebp
    jl timeutil_at_041f
    jne timeutil_at_0424
    mov eax, dword ptr [eax]
    cmp eax, dword ptr [edx]
    jge timeutil_at_0424
timeutil_at_041f:
    {noimm8s} mov ebx, 1
timeutil_at_0424:
    mov eax, ebx
    pop ebp
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
