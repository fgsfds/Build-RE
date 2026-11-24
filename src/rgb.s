# Reconstructed rgb.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
RGB_FindEGAColors_:
    push ebx
    push ecx
    push edx
    xor edx, edx
    xor eax, eax
rgb_at_0007:
    xor ebx, ebx
    mov bl, byte ptr [eax + _egargb]
    mov ecx, ebx
    xor ebx, ebx
    mov bl, byte ptr [eax + _egargb + 1]
    sar ecx, 2
    sar ebx, 2
    shl ecx, 0xc
    shl ebx, 6
    add ecx, ebx
    xor ebx, ebx
    mov bl, byte ptr [eax + _egargb + 2]
    sar ebx, 2
    inc edx
    mov bl, byte ptr [ecx + ebx + _RGB_Lookup]
    add eax, 3
    mov byte ptr [edx + _RGB_Lookup + 262143], bl
    cmp edx, 0x10
    jl rgb_at_0007
    pop edx
    pop ecx
    pop ebx
    ret
RGB_MakeWeightTable_:
    push ebx
    push ecx
    push edx
    xor eax, eax
    xor edx, edx
rgb_at_0053:
    mov ebx, eax
    imul ebx, eax
    add edx, 4
    lea ecx, [ebx + ebx*2]
    mov dword ptr [edx + _WeightGreen + 1020], ecx
    lea ecx, [ebx + ebx*4]
    inc eax
    add ebx, ebx
    mov dword ptr [edx + _WeightBlue + 1020], ecx
    mov dword ptr [edx + _RGB_EGATable + 12], ebx
    {noimm8s} cmp eax, 0x100
    jl rgb_at_0053
    {noimm8s} mov dword ptr [_WeightTable], 1
    pop edx
    pop ecx
    pop ebx
    ret
    nop
RGB_FindBestColor_:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov word ptr [esp + 8], ax
    mov word ptr [esp + 4], dx
    mov word ptr [esp + 0xc], bx
    mov edx, ecx
    cmp dword ptr [_WeightTable], 0
    jne rgb_at_00b1
    call RGB_MakeWeightTable_
rgb_at_00b1:
    mov eax, dword ptr [esp + 6]
    mov ebx, dword ptr [esp + 2]
    sar eax, 0x10
    sar ebx, 0x10
    mov eax, dword ptr [eax*4 + _WeightRed]
    mov ecx, dword ptr [ebx*4 + _WeightGreen]
    add ecx, eax
    mov eax, dword ptr [esp + 0xa]
    xor edi, edi
    sar eax, 0x10
    mov dword ptr [esp], edi
    mov esi, dword ptr [eax*4 + _WeightBlue]
    mov eax, edx
    add ecx, esi
    xor edx, edx
rgb_at_00e8:
    mov ebx, dword ptr [esp + 6]
    mov edi, dword ptr [esp + 2]
    movzx esi, byte ptr [eax]
    sar ebx, 0x10
    sar edi, 0x10
    sub ebx, esi
    movzx esi, byte ptr [eax + 1]
    mov ebp, dword ptr [esp + 0xa]
    sub edi, esi
    sar ebp, 0x10
    mov esi, edi
    movzx edi, byte ptr [eax + 2]
    sub ebp, edi
    mov edi, ebp
    mov ebx, dword ptr [ebx*4 + _WeightRed]
    mov ebp, dword ptr [esi*4 + _WeightGreen]
    mov esi, dword ptr [edi*4 + _WeightBlue]
    add ebx, ebp
    add ebx, esi
    cmp ebx, ecx
    jge rgb_at_013c
    test ebx, ebx
    jne rgb_at_0137
    mov al, dl
    jmp rgb_at_014b
rgb_at_0137:
    mov ecx, ebx
    mov dword ptr [esp], edx
rgb_at_013c:
    inc edx
    add eax, 3
    {noimm8s} cmp edx, 0xff
    jle rgb_at_00e8
    mov al, byte ptr [esp]
rgb_at_014b:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
RGB_GetPalette_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    {noimm8s} mov edx, 0x3c7
    xor al, al
    out dx, al
    mov ebx, ecx
    {noimm8s} mov edx, 0x3c9
    {noimm8s} add ecx, 0x300
rgb_at_016e:
    sub eax, eax
    in al, dx
    inc ebx
    shl al, 2
    mov byte ptr [ebx - 1], al
    cmp ebx, ecx
    jne rgb_at_016e
    pop edx
    pop ecx
    pop ebx
    ret
RGB_GetBestColor_:
    push ecx
    push esi
    push edi
    {noimm8s} sub esp, 0x304
    mov word ptr [esp + 0x300], ax
    mov edi, edx
    mov esi, ebx
    {noimm8s} mov edx, 0x3c7
    xor al, al
    mov ebx, esp
    out dx, al
    {noimm8s} mov edx, 0x3c9
    lea ecx, [ebx + 0x300]
rgb_at_01aa:
    sub eax, eax
    in al, dx
    inc ebx
    shl al, 2
    mov byte ptr [ebx - 1], al
    cmp ebx, ecx
    jne rgb_at_01aa
    mov eax, dword ptr [esp + 0x2fe]
    mov ecx, esp
    movsx ebx, si
    movsx edx, di
    sar eax, 0x10
    call RGB_FindBestColor_
    {noimm8s} add esp, 0x304
    pop edi
    pop esi
    pop ecx
    ret
    {disp8} lea eax, [eax]
RGB_MakeColorTable_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x320
    {noimm8s} mov edx, 0x3c7
    mov ebx, esp
    xor al, al
    {noimm8s} mov esi, 0x3c9
    out dx, al
    lea ecx, [ebx + 0x300]
    mov edx, esi
rgb_at_01ff:
    sub eax, eax
    in al, dx
    inc ebx
    shl al, 2
    mov byte ptr [ebx - 1], al
    cmp ebx, ecx
    jne rgb_at_01ff
    xor edx, esi
    mov dword ptr [esp + 0x30c], edx
    mov eax, dword ptr [esp + 0x30c]
    xor ebx, ecx
    shl eax, 2
    mov dword ptr [esp + 0x308], ebx
    mov dword ptr [esp + 0x310], eax
rgb_at_0230:
    mov eax, dword ptr [esp + 0x310]
    xor ebp, ebp
    mov word ptr [esp + 0x31c], ax
    mov eax, dword ptr [esp + 0x308]
    mov dword ptr [esp + 0x304], ebp
    mov dword ptr [esp + 0x300], eax
    mov eax, dword ptr [esp + 0x304]
    shl eax, 2
    mov dword ptr [esp + 0x318], eax
rgb_at_0267:
    mov eax, dword ptr [esp + 0x318]
    xor esi, esi
    mov ebp, dword ptr [esp + 0x300]
    mov edi, esi
    mov word ptr [esp + 0x314], ax
    shl edi, 2
rgb_at_0284:
    mov edx, dword ptr [esp + 0x312]
    mov eax, dword ptr [esp + 0x31a]
    mov ecx, esp
    movsx ebx, di
    inc ebp
    sar edx, 0x10
    sar eax, 0x10
    inc esi
    call RGB_FindBestColor_
    add edi, 4
    mov byte ptr [ebp + _tokenready + 3], al
    cmp esi, 0x40
    jl rgb_at_0284
    mov eax, dword ptr [esp + 0x300]
    mov ebx, dword ptr [esp + 0x318]
    mov edx, dword ptr [esp + 0x304]
    add eax, 0x40
    add ebx, 4
    inc edx
    mov dword ptr [esp + 0x300], eax
    mov dword ptr [esp + 0x318], ebx
    mov dword ptr [esp + 0x304], edx
    cmp edx, 0x40
    {disp32} jl rgb_at_0267
    mov ecx, dword ptr [esp + 0x308]
    mov edx, dword ptr [esp + 0x310]
    mov esi, dword ptr [esp + 0x30c]
    {noimm8s} add ecx, 0x1000
    add edx, 4
    inc esi
    mov dword ptr [esp + 0x308], ecx
    mov dword ptr [esp + 0x310], edx
    mov dword ptr [esp + 0x30c], esi
    cmp esi, 0x40
    {disp32} jl rgb_at_0230
    call RGB_FindEGAColors_
    {noimm8s} add esp, 0x320
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
