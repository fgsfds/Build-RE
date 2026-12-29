# Reconstructed mktime module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
mktime_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, eax
    {noimm8s} mov esi, 0xc
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x10]
    sar edx, 0x1f
    idiv esi
    {noimm8s} mov ebx, OFFSET FLAT:___diyr
    mov esi, dword ptr [ebp + 0x14]
    mov edi, edx
    {noimm8s} cmp esi, 0xf4fb7ea1
    jge mktime_at_0034
mktime_at_002a:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp mktime_at_014d
mktime_at_0034:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, eax
    {noimm8s} mov ecx, 0xc
    sar edx, 0x1f
    idiv ecx
    add esi, eax
mktime_at_0045:
    test edi, edi
    jge mktime_at_004f
    dec esi
    add edi, 0xc
    jmp mktime_at_0045
mktime_at_004f:
    test esi, esi
    jl mktime_at_002a
    lea eax, [esi + 0x76c]
    call __leapyear_
    test eax, eax
    je mktime_at_0067
    {noimm8s} mov ebx, OFFSET FLAT:___dilyr
mktime_at_0067:
    mov eax, esi
    shl eax, 3
    add eax, esi
    shl eax, 3
    add eax, esi
    lea ecx, [esi + 3]
    mov edx, eax
    shl eax, 2
    sar ecx, 2
    add eax, edx
    lea edx, [eax + ecx]
    movsx eax, word ptr [ebx + edi*2]
    mov edi, dword ptr [ebp + 0xc]
    add eax, edx
    add edi, eax
    dec edi
    test esi, esi
    je mktime_at_0094
    dec edi
mktime_at_0094:
    mov edx, dword ptr [ebp + 8]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    shl eax, 2
    mov edx, dword ptr [ebp + 4]
    add edx, eax
    mov eax, edx
    shl eax, 4
    sub eax, edx
    {disp8} mov esi, dword ptr [ebp]
    shl eax, 2
    add esi, eax
mktime_at_00b5:
    test esi, esi
    jge mktime_at_00c2
    dec edi
    {noimm8s} add esi, 0x15180
    jmp mktime_at_00b5
mktime_at_00c2:
    mov eax, edi
    mov edx, esi
    mov ecx, ebp
    xor ebx, ebx
    call __brktime_
    call tzset_
    mov edx, dword ptr [_timezone]
    mov ebx, dword ptr [ebp + 0x20]
    add esi, edx
    test ebx, ebx
    jge mktime_at_00ea
    mov eax, ebp
    call __isindst_
mktime_at_00ea:
    cmp dword ptr [ebp + 0x20], 0
    jle mktime_at_00f6
    sub esi, dword ptr [___dst_adjust]
mktime_at_00f6:
    test esi, esi
    jge mktime_at_0103
    dec edi
    {noimm8s} add esi, 0x15180
    jmp mktime_at_00f6
mktime_at_0103:
    {noimm8s} cmp edi, 0x63de
    {disp32} jl mktime_at_002a
    jne mktime_at_012d
    mov eax, dword ptr [_timezone]
    {noimm8s} sub esi, 0x15180
    test eax, eax
    {disp32} jle mktime_at_002a
    test esi, esi
    jge mktime_at_014b
    {disp32} jmp mktime_at_002a
mktime_at_012d:
    lea eax, [edi - 0x63df]
    mov edi, eax
    shl edi, 3
    sub edi, eax
    shl edi, 5
    add edi, eax
    shl edi, 7
    mov eax, edi
    shl edi, 2
    sub edi, eax
    add esi, edi
mktime_at_014b:
    mov eax, esi
mktime_at_014d:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
