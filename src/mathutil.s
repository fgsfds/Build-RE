# Reconstructed mathutil.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
FindDistance2D_:
    push ebx
    push ecx
    push esi
    mov ebx, eax
    mov ecx, edx
    cdq
    xor eax, edx
    sub eax, edx
    mov esi, eax
    mov ebx, eax
    mov eax, ecx
    cdq
    xor eax, edx
    sub eax, edx
    mov ecx, eax
    test eax, eax
    jne mathutil_at_0023
    mov eax, esi
    pop esi
    pop ecx
    pop ebx
    ret
mathutil_at_0023:
    test esi, esi
    je mathutil_at_0057
    cmp esi, eax
    jge mathutil_at_0033
    xor ebx, eax
    mov ecx, ebx
    xor ecx, eax
    xor ebx, ecx
mathutil_at_0033:
    mov eax, ecx
    sar eax, 1
    add ecx, eax
    mov eax, ebx
    mov esi, ebx
    sar eax, 5
    sub esi, eax
    sar ebx, 7
    mov eax, esi
    sub eax, ebx
    mov ebx, ecx
    sar ebx, 2
    add ebx, eax
    mov eax, ecx
    sar eax, 6
    add eax, ebx
mathutil_at_0057:
    pop esi
    pop ecx
    pop ebx
    ret
    nop
FindDistance3D_:
    push ecx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov esi, edx
    cdq
    xor eax, edx
    sub eax, edx
    mov ebp, eax
    mov ecx, eax
    mov eax, esi
    cdq
    xor eax, edx
    sub eax, edx
    mov edi, eax
    mov esi, eax
    mov eax, ebx
    cdq
    xor eax, edx
    sub eax, edx
    mov ebx, eax
    cmp ebp, edi
    jge mathutil_at_008d
    xor ecx, edi
    mov esi, ecx
    xor esi, edi
    xor ecx, esi
mathutil_at_008d:
    cmp ecx, ebx
    jge mathutil_at_0097
    xor ecx, ebx
    xor ebx, ecx
    xor ecx, ebx
mathutil_at_0097:
    mov eax, ecx
    sar eax, 4
    add ebx, esi
    sub ecx, eax
    mov eax, ebx
    sar eax, 2
    add ecx, eax
    mov eax, ebx
    sar eax, 3
    add eax, ecx
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
FindDistance3D_HP_:
    push ecx
    push esi
    push edi
    mov ecx, edx
    mov esi, ebx
    sar eax, 5
    mov ebx, eax
    sar ecx, 5
    imul ebx
    {noimm8s} add eax, 0x8000
    adc edx, 0
    shrd eax, edx, 0x10
    mov edi, eax
    mov ebx, ecx
    mov eax, ecx
    sar esi, 5
    imul ebx
    {noimm8s} add eax, 0x8000
    adc edx, 0
    shrd eax, edx, 0x10
    mov ecx, eax
    mov ebx, esi
    mov eax, esi
    add ecx, edi
    imul ebx
    {noimm8s} add eax, 0x8000
    adc edx, 0
    shrd eax, edx, 0x10
    add ecx, eax
    xor eax, eax
    {noimm8s} mov ebx, 0x40000000
mathutil_at_0107:
    mov edx, ecx
    sub edx, ebx
    jb mathutil_at_011e
    sub edx, eax
    jb mathutil_at_011e
    mov ecx, edx
    shr eax, 1
    or eax, ebx
    shr ebx, 2
    jne mathutil_at_0107
    je mathutil_at_0125
mathutil_at_011e:
    shr eax, 1
    shr ebx, 2
    jne mathutil_at_0107
mathutil_at_0125:
    {noimm8s} mov ebx, 0x4000
    shl eax, 0x10
    shl ecx, 0x10
mathutil_at_0130:
    mov edx, ecx
    sub edx, ebx
    jb mathutil_at_0147
    sub edx, eax
    jb mathutil_at_0147
    mov ecx, edx
    shr eax, 1
    or eax, ebx
    shr ebx, 2
    jne mathutil_at_0130
    jmp mathutil_at_014e
mathutil_at_0147:
    shr eax, 1
    shr ebx, 2
    jne mathutil_at_0130
mathutil_at_014e:
    nop
    shl eax, 5
    pop edi
    pop esi
    pop ecx
    ret
    {load} mov eax, eax
ArcTangentAppx_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    mov esi, edx
    test eax, eax
    jne mathutil_at_0170
    test edx, edx
    {disp32} je mathutil_at_0206
mathutil_at_0170:
    mov eax, edi
    cdq
    xor eax, edx
    sub eax, edx
    mov ecx, eax
    mov ebp, eax
    mov eax, esi
    cdq
    xor eax, edx
    sub eax, edx
    mov dword ptr [esp], eax
    cmp ecx, eax
    jl mathutil_at_018d
    mov ebx, ecx
    jmp mathutil_at_0191
mathutil_at_018d:
    mov ebx, eax
    mov eax, ecx
mathutil_at_0191:
    cdq
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    test edi, edi
    jl mathutil_at_01c2
    test esi, esi
    jl mathutil_at_01af
    cmp ebp, dword ptr [esp]
    jge mathutil_at_01ee
    {noimm8s} mov ecx, 0x20000
    jmp mathutil_at_01ea
mathutil_at_01af:
    cmp ebp, dword ptr [esp]
    jl mathutil_at_01bb
    {noimm8s} mov ecx, 0x80000
    jmp mathutil_at_01ea
mathutil_at_01bb:
    {noimm8s} add eax, 0x60000
    jmp mathutil_at_01ee
mathutil_at_01c2:
    test esi, esi
    jl mathutil_at_01d9
    cmp ebp, dword ptr [esp]
    jl mathutil_at_01d2
    {noimm8s} mov ecx, 0x40000
    jmp mathutil_at_01ea
mathutil_at_01d2:
    {noimm8s} add eax, 0x20000
    jmp mathutil_at_01ee
mathutil_at_01d9:
    cmp ebp, dword ptr [esp]
    jl mathutil_at_01e5
    {noimm8s} add eax, 0x40000
    jmp mathutil_at_01ee
mathutil_at_01e5:
    {noimm8s} mov ecx, 0x60000
mathutil_at_01ea:
    sub ecx, eax
    mov eax, ecx
mathutil_at_01ee:
    {noimm8s} mov ebx, 0xff
    imul ebx
    {noimm8s} add eax, 0x8000
    adc edx, 0
    shrd eax, edx, 0x10
    {noimm8s} and eax, 0x7ff
mathutil_at_0206:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
