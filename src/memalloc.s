# Reconstructed memalloc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__MemAllocator:
    push esi
    push edi
    push ecx
    push ds
    mov ds, edx
    or eax, eax
    je memalloc_at_004f
    add eax, 7
    jb memalloc_at_004f
    and al, 0xfc
    {noimm8s} mov edx, 0xc
    sub eax, edx
    cmc
    sbb ecx, ecx
    and eax, ecx
    add eax, edx
    cmp eax, dword ptr [ebx + 0x14]
    ja memalloc_at_004f
    mov esi, dword ptr [ebx + 0xc]
    mov edi, dword ptr [ebx + 0x10]
    cmp eax, edi
    ja memalloc_at_0033
    mov esi, dword ptr [ebx + 0x28]
    sub edi, edi
memalloc_at_0033:
    mov edx, dword ptr [esi]
    cmp eax, edx
    jbe memalloc_at_0053
    sub edi, edx
    cmc
    sbb ecx, ecx
    and edi, ecx
    add edi, edx
    lea edx, [ebx + 0x20]
    mov esi, dword ptr [esi + 8]
    cmp esi, edx
    jne memalloc_at_0033
    mov dword ptr [ebx + 0x14], edi
memalloc_at_004f:
    sub eax, eax
    jmp memalloc_at_009e
memalloc_at_0053:
    sub edx, eax
    mov dword ptr [ebx + 0x10], edi
    inc dword ptr [ebx + 0x18]
    mov ecx, dword ptr [esi + 8]
    cmp edx, 0xc
    jb memalloc_at_0081
    mov edi, esi
    add edi, eax
    mov dword ptr [ebx + 0xc], edi
    mov dword ptr [edi], edx
    mov dword ptr [esi], eax
    mov ebx, dword ptr [esi + 4]
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [ebx + 8], edi
    mov ebx, ecx
    mov dword ptr [ebx + 4], edi
    jmp memalloc_at_0096
memalloc_at_0081:
    dec dword ptr [ebx + 0x1c]
    mov eax, esi
    mov edi, ecx
    mov esi, dword ptr [esi + 4]
    mov dword ptr [esi + 8], edi
    mov dword ptr [edi + 4], esi
    mov dword ptr [ebx + 0xc], esi
    mov esi, eax
memalloc_at_0096:
    or dword ptr [esi], 1
    mov eax, esi
    add eax, 4
memalloc_at_009e:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret
memalloc_at_00a3:
    {disp32} jmp memalloc_at_01ae
__MemFree:
    push esi
    push edi
    push ecx
    push ds
    mov ds, edx
    or eax, eax
    je memalloc_at_00a3
    mov esi, eax
    sub esi, 4
    mov eax, dword ptr [esi]
    test al, 1
    je memalloc_at_00a3
    and al, 0xfe
    mov edi, esi
    add edi, eax
    {noimm8s} test dword ptr [edi], 1
    jne memalloc_at_00ea
    cmp edi, dword ptr [ebx + 0xc]
    jne memalloc_at_00d3
    mov dword ptr [ebx + 0xc], esi
memalloc_at_00d3:
    add eax, dword ptr [edi]
    mov dword ptr [esi], eax
    push ebx
    mov ebx, dword ptr [edi + 4]
    mov edi, dword ptr [edi + 8]
    mov dword ptr [ebx + 8], edi
    mov dword ptr [edi + 4], ebx
    pop ebx
    dec dword ptr [ebx + 0x1c]
    jmp memalloc_at_0166
memalloc_at_00ea:
    mov dword ptr [esi], eax
    mov edi, dword ptr [ebx + 0xc]
    cmp esi, edi
    jae memalloc_at_0101
    cmp esi, dword ptr [edi + 4]
    ja memalloc_at_0166
    mov edi, dword ptr [ebx + 0x28]
    cmp esi, edi
    jb memalloc_at_0166
    jmp memalloc_at_0110
memalloc_at_0101:
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb memalloc_at_0166
    lea edi, [ebx + 0x20]
    cmp esi, dword ptr [ebx + 0x24]
    ja memalloc_at_0166
memalloc_at_0110:
    sub edx, edx
    mov eax, dword ptr [ebx + 0x18]
    mov ecx, dword ptr [ebx + 0x1c]
    inc ecx
    div ecx
    dec ecx
    cmp eax, ecx
    jae memalloc_at_0145
    mov edx, dword ptr [ebx + 0x18]
    sub edx, ecx
    add eax, eax
    cmp edx, ecx
    ja memalloc_at_012d
    sub eax, eax
memalloc_at_012d:
    mov edi, esi
    add edi, dword ptr [esi]
memalloc_at_0131:
    mov edx, dword ptr [edi]
    test dl, 1
    je memalloc_at_0166
    cmp edx, -1
    je memalloc_at_0145
    and dl, 0xfe
    add edi, edx
    dec eax
    jne memalloc_at_0131
memalloc_at_0145:
    mov edi, dword ptr [ebx + 0xc]
    cmp esi, edi
    jae memalloc_at_014f
    mov edi, dword ptr [ebx + 0x28]
memalloc_at_014f:
    cmp esi, edi
    jb memalloc_at_0166
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb memalloc_at_0166
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb memalloc_at_0166
    mov edi, dword ptr [edi + 8]
    jmp memalloc_at_014f
memalloc_at_0166:
    mov edx, dword ptr [edi + 4]
    mov ecx, dword ptr [esi]
    xchg edx, edi
    mov eax, edi
    add eax, dword ptr [edi]
    cmp eax, esi
    jne memalloc_at_0185
    add ecx, dword ptr [edi]
    mov dword ptr [edi], ecx
    cmp esi, dword ptr [ebx + 0xc]
    jne memalloc_at_0181
    mov dword ptr [ebx + 0xc], edi
memalloc_at_0181:
    mov esi, edi
    jmp memalloc_at_0196
memalloc_at_0185:
    inc dword ptr [ebx + 0x1c]
    mov dword ptr [esi + 8], edx
    mov dword ptr [esi + 4], edi
    mov dword ptr [edi + 8], esi
    mov edi, edx
    mov dword ptr [edi + 4], esi
memalloc_at_0196:
    dec dword ptr [ebx + 0x18]
    cmp esi, dword ptr [ebx + 0xc]
    jae memalloc_at_01a6
    cmp ecx, dword ptr [ebx + 0x10]
    jbe memalloc_at_01a6
    mov dword ptr [ebx + 0x10], ecx
memalloc_at_01a6:
    cmp ecx, dword ptr [ebx + 0x14]
    jbe memalloc_at_01ae
    mov dword ptr [ebx + 0x14], ecx
memalloc_at_01ae:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret
ps_module_end:
