# Reconstructed tzset module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CacheOSTZ_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    mov eax, dword ptr [_tzFlag]
    mov cl, byte ptr [_tzFlag]
    and eax, 1
    and cl, 0xfe
    mov ebx, eax
    mov byte ptr [_tzFlag], cl
    not ebx
    mov ecx, dword ptr [_tzFlag]
    and ebx, 1
    or ecx, ebx
    mov dword ptr [_tzFlag], ecx
    test edx, edx
    setne dl
    mov ch, byte ptr [_tzFlag]
    and edx, 1
    and ch, 0xfd
    mov byte ptr [_tzFlag], ch
    add edx, edx
    or dword ptr [_tzFlag], edx
    pop edx
    pop ecx
    pop ebx
    ret
tryOSTimeZone_:
    mov ah, byte ptr [_tzFlag]
    test ah, 1
    je tzset_at_0064
    test ah, 2
    jne tzset_at_006b
tzset_at_0064:
    or byte ptr [_tzFlag], 2
tzset_at_006b:
    ret
tzset_:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24812
    call getenv_
    test eax, eax
    je tryOSTimeZone_
__parse_tz_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    xor edx, edx
    {noimm8s} mov ebx, OFFSET FLAT:_timezone
    mov dword ptr [_daylight], edx
    {noimm8s} mov edx, OFFSET FLAT:_stzone
    call parse_offset_
    mov ecx, eax
    mov ah, byte ptr [eax]
    test ah, ah
    {disp32} jne tzset_at_0302
    mov byte ptr [_dtzone], ah
    {disp32} jmp tzset_at_03c6
parse_time_:
    push ebx
    push ecx
    mov ecx, edx
    xor ebx, ebx
tzset_at_00b7:
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x30
    jl tzset_at_00d0
    cmp edx, 0x39
    jg tzset_at_00d0
    imul ebx, ebx, 0xa
    add edx, ebx
    inc eax
    lea ebx, [edx - 0x30]
    jmp tzset_at_00b7
tzset_at_00d0:
    mov dword ptr [ecx], ebx
    pop ecx
    pop ebx
    ret
parse_offset_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov ebp, eax
    mov dword ptr [esp + 0x10], edx
    xor eax, eax
    {disp8} mov al, byte ptr [ebp]
    cmp eax, 0x3a
    jne tzset_at_00ed
    inc ebp
tzset_at_00ed:
    mov esi, ebp
tzset_at_00ef:
    {disp8} mov dl, byte ptr [ebp]
    test dl, dl
    je tzset_at_0116
    xor eax, eax
    mov al, dl
    cmp eax, 0x2c
    je tzset_at_0116
    cmp eax, 0x2d
    je tzset_at_0116
    cmp eax, 0x2b
    je tzset_at_0116
    cmp eax, 0x30
    jl tzset_at_0113
    cmp eax, 0x39
    jle tzset_at_0116
tzset_at_0113:
    inc ebp
    jmp tzset_at_00ef
tzset_at_0116:
    mov eax, ebp
    sub eax, esi
    mov dword ptr [esp + 0xc], eax
    cmp eax, 0x1e
    jle tzset_at_012b
    {noimm8s} mov dword ptr [esp + 0xc], 0x1e
tzset_at_012b:
    mov ecx, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x10]
    push es
    mov eax, ds
    mov es, eax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    pop es
    mov ecx, dword ptr [esp + 0xc]
    lea eax, [edi + ecx]
    mov byte ptr [eax], 0
    xor eax, eax
    xor ecx, ecx
    mov al, dl
    lea edx, [ebp + 1]
    cmp eax, 0x2d
    jne tzset_at_0168
    {noimm8s} mov ecx, 1
    jmp tzset_at_016d
tzset_at_0168:
    cmp eax, 0x2b
    jne tzset_at_016f
tzset_at_016d:
    mov ebp, edx
tzset_at_016f:
    {disp8} mov al, byte ptr [ebp]
    {noimm8s} and eax, 0xff
    cmp eax, 0x30
    {disp32} jl tzset_at_01f4
    cmp eax, 0x39
    jg tzset_at_01f4
    lea edx, [esp + 8]
    xor esi, esi
    mov eax, ebp
    mov dword ptr [esp], esi
    mov dword ptr [esp + 4], esi
    mov dword ptr [esp + 8], esi
    call parse_time_
    xor edx, edx
    mov dl, byte ptr [eax]
    mov ebp, eax
    cmp edx, 0x3a
    jne tzset_at_01c7
    lea edx, [esp + 4]
    inc eax
    call parse_time_
    xor edx, edx
    mov dl, byte ptr [eax]
    mov ebp, eax
    cmp edx, 0x3a
    jne tzset_at_01c7
    mov edx, esp
    inc eax
    call parse_time_
    mov ebp, eax
tzset_at_01c7:
    mov esi, dword ptr [esp + 8]
    mov eax, esi
    shl eax, 4
    sub eax, esi
    mov esi, dword ptr [esp + 4]
    shl eax, 2
    add esi, eax
    mov eax, esi
    shl eax, 4
    sub eax, esi
    mov edx, dword ptr [esp]
    shl eax, 2
    add edx, eax
    mov dword ptr [ebx], edx
    test ecx, ecx
    je tzset_at_01f4
    neg edx
    mov dword ptr [ebx], edx
tzset_at_01f4:
    mov eax, ebp
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
parse_rule_:
    push ebx
    push ecx
    push esi
    sub esp, 0x10
    mov ebx, eax
    mov ecx, edx
    xor eax, eax
    mov al, byte ptr [ebx]
    {noimm8s} mov esi, 0xffffffff
    cmp eax, 0x4a
    jne tzset_at_021d
    {noimm8s} mov esi, 1
    add ebx, esi
tzset_at_021d:
    xor eax, eax
    mov al, byte ptr [ebx]
    cmp eax, 0x4d
    jne tzset_at_0229
    inc ebx
    xor esi, esi
tzset_at_0229:
    lea edx, [esp + 0xc]
    mov eax, ebx
    mov dword ptr [ecx + 0x20], esi
    call parse_time_
    mov edx, eax
    mov ebx, eax
    test esi, esi
    je tzset_at_0248
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0x1c], eax
    jmp tzset_at_0295
tzset_at_0248:
    mov eax, dword ptr [esp + 0xc]
    dec eax
    mov dword ptr [ecx + 0x10], eax
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x2e
    jne tzset_at_028e
    lea eax, [edx + 1]
    lea edx, [esp + 0xc]
    call parse_time_
    mov edx, eax
    mov ebx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0xc], eax
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x2e
    jne tzset_at_028e
    lea eax, [edx + 1]
    lea edx, [esp + 0xc]
    call parse_time_
    mov ebx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0x18], eax
tzset_at_028e:
    {noimm8s} mov dword ptr [ecx + 0x1c], 0
tzset_at_0295:
    {noimm8s} mov edx, 2
    xor esi, esi
    xor eax, eax
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp], esi
    mov dword ptr [esp + 4], esi
    mov al, byte ptr [ebx]
    cmp eax, 0x2f
    jne tzset_at_02e6
    lea edx, [esp + 8]
    lea eax, [ebx + 1]
    call parse_time_
    xor edx, edx
    mov dl, byte ptr [eax]
    mov ebx, eax
    cmp edx, 0x3a
    jne tzset_at_02e6
    lea edx, [esp + 4]
    inc eax
    call parse_time_
    xor edx, edx
    mov dl, byte ptr [eax]
    mov ebx, eax
    cmp edx, 0x3a
    jne tzset_at_02e6
    mov edx, esp
    inc eax
    call parse_time_
    mov ebx, eax
tzset_at_02e6:
    mov eax, dword ptr [esp]
    mov dword ptr [ecx], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [ecx + 4], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [ecx + 8], eax
    mov eax, ebx
    add esp, 0x10
    pop esi
    pop ecx
    pop ebx
    ret
tzset_at_0302:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, OFFSET FLAT:_dtzone
    mov eax, dword ptr [_timezone]
    mov dword ptr [_daylight], ebx
    {noimm8s} sub eax, 0xe10
    mov ebx, esp
    mov dword ptr [esp], eax
    mov eax, ecx
    call parse_offset_
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [_timezone]
    sub ebx, ecx
    mov dword ptr [___dst_adjust], ebx
    xor ebx, ebx
    mov bl, byte ptr [eax]
    mov edx, eax
    cmp ebx, 0x2c
    jne tzset_at_0351
    {noimm8s} mov edx, OFFSET FLAT:___start_dst
    inc eax
    call parse_rule_
    mov edx, eax
tzset_at_0351:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x2c
    jne tzset_at_03c6
    lea eax, [edx + 1]
    {noimm8s} mov edx, OFFSET FLAT:___end_dst
    call parse_rule_
    mov eax, dword ptr [___dst_adjust]
    mov edx, eax
    {noimm8s} mov ebx, 0xe10
    sar edx, 0x1f
    idiv ebx
    mov esi, dword ptr [___end_dst + 8]
    sub esi, eax
    mov eax, dword ptr [___dst_adjust]
    mov edx, eax
    {noimm8s} mov ebx, 0x3c
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov edi, dword ptr [___end_dst + 4]
    mov eax, dword ptr [___dst_adjust]
    sub edi, edx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov ebp, dword ptr [___end_dst]
    mov dword ptr [___end_dst + 8], esi
    sub ebp, edx
    mov dword ptr [___end_dst + 4], edi
    mov dword ptr [___end_dst], ebp
tzset_at_03c6:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
