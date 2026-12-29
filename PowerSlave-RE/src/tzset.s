# Reconstructed tzset module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
tryOSTimeZone_:
    ret
tzset_:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25304
    call getenv_
    test eax, eax
    {disp32} jne __parse_tz_
    ret
parse_time_:
    push ebx
    push ecx
    mov ecx, edx
    xor edx, edx
tzset_at_001a:
    mov bl, byte ptr [eax]
    cmp bl, 0x30
    jb tzset_at_0035
    cmp bl, 0x39
    ja tzset_at_0035
    imul edx, edx, 0xa
    xor ebx, ebx
    mov bl, byte ptr [eax]
    add edx, ebx
    inc eax
    sub edx, 0x30
    jmp tzset_at_001a
tzset_at_0035:
    mov dword ptr [ecx], edx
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
    cmp byte ptr [eax], 0x3a
    jne tzset_at_004d
    inc ebp
tzset_at_004d:
    mov esi, ebp
tzset_at_004f:
    {disp8} mov dl, byte ptr [ebp]
    test dl, dl
    je tzset_at_0072
    cmp dl, 0x2c
    je tzset_at_0072
    cmp dl, 0x2d
    je tzset_at_0072
    cmp dl, 0x2b
    je tzset_at_0072
    cmp dl, 0x30
    jb tzset_at_006f
    cmp dl, 0x39
    jbe tzset_at_0072
tzset_at_006f:
    inc ebp
    jmp tzset_at_004f
tzset_at_0072:
    mov eax, ebp
    sub eax, esi
    mov dword ptr [esp + 0xc], eax
    cmp eax, 0x1e
    jle tzset_at_0087
    {noimm8s} mov dword ptr [esp + 0xc], 0x1e
tzset_at_0087:
    mov edi, dword ptr [esp + 0x10]
    mov ecx, dword ptr [esp + 0xc]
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
    xor esi, esi
    mov byte ptr [eax], 0
    lea eax, [ebp + 1]
    cmp dl, 0x2d
    jne tzset_at_00c0
    {noimm8s} mov esi, 1
    jmp tzset_at_00c5
tzset_at_00c0:
    cmp dl, 0x2b
    jne tzset_at_00c7
tzset_at_00c5:
    mov ebp, eax
tzset_at_00c7:
    {disp8} mov al, byte ptr [ebp]
    cmp al, 0x30
    {disp32} jb tzset_at_0146
    cmp al, 0x39
    ja tzset_at_0146
    lea edx, [esp + 8]
    xor edi, edi
    mov eax, ebp
    mov dword ptr [esp], edi
    mov dword ptr [esp + 4], edi
    mov dword ptr [esp + 8], edi
    call parse_time_
    mov edx, eax
    mov cl, byte ptr [eax]
    mov ebp, eax
    cmp cl, 0x3a
    jne tzset_at_0117
    lea edx, [esp + 4]
    inc eax
    call parse_time_
    mov edx, eax
    mov ch, byte ptr [eax]
    mov ebp, eax
    cmp ch, cl
    jne tzset_at_0117
    mov edx, esp
    inc eax
    call parse_time_
    mov ebp, eax
tzset_at_0117:
    mov edx, dword ptr [esp + 8]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    mov edx, dword ptr [esp + 4]
    shl eax, 2
    add edx, eax
    mov eax, edx
    shl eax, 4
    sub eax, edx
    mov edx, dword ptr [esp]
    shl eax, 2
    add edx, eax
    mov dword ptr [ebx], edx
    test esi, esi
    je tzset_at_0146
    mov ecx, edx
    neg ecx
    mov dword ptr [ebx], ecx
tzset_at_0146:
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
    mov ah, byte ptr [eax]
    {noimm8s} mov esi, 0xffffffff
    cmp ah, 0x4a
    jne tzset_at_016d
    {noimm8s} mov esi, 1
    add ebx, esi
tzset_at_016d:
    cmp byte ptr [ebx], 0x4d
    jne tzset_at_0175
    inc ebx
    xor esi, esi
tzset_at_0175:
    lea edx, [esp + 0xc]
    mov eax, ebx
    mov dword ptr [ecx + 0x20], esi
    call parse_time_
    mov edx, eax
    mov ebx, eax
    test esi, esi
    je tzset_at_0194
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0x1c], eax
    jmp tzset_at_01d9
tzset_at_0194:
    mov eax, dword ptr [esp + 0xc]
    dec eax
    mov dword ptr [ecx + 0x10], eax
    cmp byte ptr [edx], 0x2e
    jne tzset_at_01d2
    lea eax, [edx + 1]
    lea edx, [esp + 0xc]
    call parse_time_
    mov edx, eax
    mov ebx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0xc], eax
    cmp byte ptr [edx], 0x2e
    jne tzset_at_01d2
    lea eax, [edx + 1]
    lea edx, [esp + 0xc]
    call parse_time_
    mov ebx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ecx + 0x18], eax
tzset_at_01d2:
    {noimm8s} mov dword ptr [ecx + 0x1c], 0
tzset_at_01d9:
    {noimm8s} mov edx, 2
    xor esi, esi
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp], esi
    mov dword ptr [esp + 4], esi
    cmp byte ptr [ebx], 0x2f
    jne tzset_at_0226
    lea edx, [esp + 8]
    lea eax, [ebx + 1]
    call parse_time_
    mov edx, eax
    mov ebx, eax
    cmp byte ptr [eax], 0x3a
    jne tzset_at_0226
    lea eax, [edx + 1]
    lea edx, [esp + 4]
    call parse_time_
    mov edx, eax
    mov ebx, eax
    cmp byte ptr [eax], 0x3a
    jne tzset_at_0226
    lea eax, [edx + 1]
    mov edx, esp
    call parse_time_
    mov ebx, eax
tzset_at_0226:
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
__parse_tz_:
    push ebx
    push ecx
    push edx
    sub esp, 4
    xor edx, edx
    {noimm8s} mov ebx, OFFSET FLAT:_timezone
    mov dword ptr [_daylight], edx
    {noimm8s} mov edx, OFFSET FLAT:_stzone
    call parse_offset_
    mov edx, eax
    mov ah, byte ptr [eax]
    test ah, ah
    jne tzset_at_026f
    mov byte ptr [_dtzone], ah
    jmp tzset_at_02ca
tzset_at_026f:
    {noimm8s} mov ebx, 1
    mov eax, dword ptr [_timezone]
    mov dword ptr [_daylight], ebx
    {noimm8s} sub eax, 0xe10
    mov ebx, esp
    mov dword ptr [esp], eax
    mov eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_dtzone
    call parse_offset_
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [_timezone]
    sub ebx, ecx
    mov dword ptr [___dst_adjust], ebx
    mov bl, byte ptr [eax]
    mov edx, eax
    cmp bl, 0x2c
    jne tzset_at_02ba
    {noimm8s} mov edx, OFFSET FLAT:___start_dst
    inc eax
    call parse_rule_
tzset_at_02ba:
    cmp byte ptr [eax], 0x2c
    jne tzset_at_02ca
    {noimm8s} mov edx, OFFSET FLAT:___end_dst
    inc eax
    call parse_rule_
tzset_at_02ca:
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
