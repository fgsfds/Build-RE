# Reconstructed gmtime module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__brktime_:
    push esi
    push edi
    push ebp
    mov edi, eax
    mov esi, edx
    mov eax, ebx
    {noimm8s} cmp edx, 0xa8c0
    jae gmtime_at_002d
    test ebx, ebx
    jle gmtime_at_002d
    lea esi, [edx + 0x15180]
    sub esi, ebx
    xor edx, edx
    {noimm8s} mov ebx, 0x15180
    mov eax, esi
    div ebx
    add edi, eax
    dec edi
    jmp gmtime_at_003c
gmtime_at_002d:
    {noimm8s} mov ebx, 0x15180
    sub esi, eax
    xor edx, edx
    mov eax, esi
    div ebx
    add edi, eax
gmtime_at_003c:
    {noimm8s} mov ebx, 0x15180
    mov eax, esi
    xor edx, edx
    div ebx
    mov ebx, edx
    {noimm8s} mov esi, 0xe10
    mov eax, ebx
    xor edx, edx
    div esi
    xor edx, edx
    mov dword ptr [ecx + 8], eax
    mov eax, ebx
    div esi
    mov ebx, edx
    {noimm8s} mov esi, 0x3c
    mov eax, ebx
    xor edx, edx
    div esi
    xor edx, edx
    mov dword ptr [ecx + 4], eax
    mov eax, ebx
    div esi
    {noimm8s} mov ebx, 0x16e
    mov eax, edi
    mov dword ptr [ecx], edx
    xor edx, edx
    div ebx
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, eax
    shl eax, 2
    add eax, ebx
    mov ebx, edi
    sub ebx, eax
    test edx, edx
    jbe gmtime_at_00a3
    lea eax, [edx - 1]
    shr eax, 2
    sub ebx, eax
gmtime_at_00a3:
    lea eax, [edx + 0x76c]
    call __leapyear_
    {noimm8s} add eax, 0x16d
gmtime_at_00b3:
    cmp ebx, eax
    jb gmtime_at_00bc
    inc edx
    sub ebx, eax
    jmp gmtime_at_00b3
gmtime_at_00bc:
    {noimm8s} mov esi, OFFSET FLAT:___diyr
    mov dword ptr [ecx + 0x14], edx
    lea eax, [edx + 0x76c]
    mov dword ptr [ecx + 0x1c], ebx
    call __leapyear_
    test eax, eax
    je gmtime_at_00db
    {noimm8s} mov esi, OFFSET FLAT:___dilyr
gmtime_at_00db:
    {noimm8s} mov ebp, 0x1f
    mov eax, ebx
    xor edx, edx
    div ebp
    mov edx, eax
    mov edx, dword ptr [esi + edx*2]
    sar edx, 0x10
    cmp ebx, edx
    jb gmtime_at_00f3
    inc eax
gmtime_at_00f3:
    mov dword ptr [ecx + 0x10], eax
    movsx eax, word ptr [esi + eax*2]
    sub ebx, eax
    xor edx, edx
    inc ebx
    lea eax, [edi + 1]
    mov dword ptr [ecx + 0xc], ebx
    {noimm8s} mov ebx, 7
    div ebx
    mov eax, ecx
    mov dword ptr [ecx + 0x18], edx
    pop ebp
    pop edi
    pop esi
    ret
_gmtime_:
    push ebx
    push ecx
    {noimm8s} mov dword ptr [edx + 0x20], 0
    mov ecx, edx
    mov eax, dword ptr [eax]
    xor ebx, ebx
    mov edx, eax
    {noimm8s} mov eax, 0x63df
    call __brktime_
    pop ecx
    pop ebx
    ret
gmtime_:
    push edx
    {noimm8s} mov edx, OFFSET FLAT:_The_time
    call _gmtime_
    pop edx
    ret
ps_module_end:
