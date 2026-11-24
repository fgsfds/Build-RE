# Reconstructed efgfmt module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_EFG_Format_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    mov edi, ebx
    {noimm8s} mov dword ptr [ebx + 0xc], 0
    mov word ptr [esp + 8], ds
    mov cl, byte ptr [edi + 0x15]
    xor ebx, ebx
    cmp cl, 0x47
    jb efgfmt_at_003d
    jbe efgfmt_at_004a
    cmp cl, 0x66
    jb efgfmt_at_0033
    jbe efgfmt_at_005f
    cmp cl, 0x67
    je efgfmt_at_004a
    {disp32} jmp efgfmt_at_00d1
efgfmt_at_0033:
    cmp cl, 0x65
    je efgfmt_at_005a
    {disp32} jmp efgfmt_at_00d1
efgfmt_at_003d:
    cmp cl, 0x45
    {disp32} jb efgfmt_at_00d1
    jbe efgfmt_at_005a
    jmp efgfmt_at_005f
efgfmt_at_004a:
    cmp dword ptr [edi + 8], 0
    jne efgfmt_at_0057
    {noimm8s} mov dword ptr [edi + 8], 1
efgfmt_at_0057:
    sub cl, 2
efgfmt_at_005a:
    {noimm8s} mov ebx, 1
efgfmt_at_005f:
    mov ebp, dword ptr [edx]
    add ebp, 8
    mov dword ptr [edx], ebp
    mov eax, dword ptr [ebp - 8]
    mov dword ptr [esp], eax
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [esp + 4], eax
    cmp dword ptr [edi + 8], -1
    jne efgfmt_at_0080
    {noimm8s} mov dword ptr [edi + 8], 6
efgfmt_at_0080:
    mov al, byte ptr [edi + 0x15]
    and al, 0x5f
    {noimm8s} and eax, 0xff
    push eax
    xor eax, eax
    mov al, cl
    push eax
    push 3
    push ebx
    lea edx, [esp + 0x10]
    xor ecx, ecx
    push 0x27
    mov eax, esi
    mov ebx, dword ptr [edi + 8]
    call _FtoS_
    mov ah, byte ptr [esi]
    cmp ah, 0x2a
    jne efgfmt_at_00af
    mov byte ptr [edi + 0x16], ah
efgfmt_at_00af:
    mov byte ptr [esi + 0x27], 0
efgfmt_at_00b3:
    cmp byte ptr [esi], 0x20
    jne efgfmt_at_00bb
    inc esi
    jmp efgfmt_at_00b3
efgfmt_at_00bb:
    mov eax, esi
    mov edx, edi
    call forcedecpt_
    mov word ptr [esp + 8], ds
    mov eax, esi
    {noimm8s} mov dword ptr [edi + 8], 0xffffffff
efgfmt_at_00d1:
    mov edx, dword ptr [esp + 8]
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
forcedecpt_:
    push ebx
    push ecx
    mov ebx, edx
    test byte ptr [edx + 0x14], 1
    jne efgfmt_at_0122
efgfmt_at_00e7:
    mov dh, byte ptr [eax]
    test dh, dh
    je efgfmt_at_00fa
    cmp dh, 0x65
    je efgfmt_at_00fa
    cmp dh, 0x45
    je efgfmt_at_00fa
    inc eax
    jmp efgfmt_at_00e7
efgfmt_at_00fa:
    mov edx, eax
    mov cl, byte ptr [ebx + 0x15]
    dec eax
    cmp cl, 0x47
    je efgfmt_at_010a
    cmp cl, 0x67
    jne efgfmt_at_0112
efgfmt_at_010a:
    cmp byte ptr [eax], 0x30
    jne efgfmt_at_0112
    dec eax
    jmp efgfmt_at_010a
efgfmt_at_0112:
    cmp byte ptr [eax], 0x2e
    je efgfmt_at_0118
    inc eax
efgfmt_at_0118:
    mov bl, byte ptr [edx]
    inc edx
    mov byte ptr [eax], bl
    inc eax
    test bl, bl
    jne efgfmt_at_0118
efgfmt_at_0122:
    pop ecx
    pop ebx
    ret
ps_module_end:
