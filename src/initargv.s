# Reconstructed initargv module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__Init_Argv_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov ebx, esp
    mov eax, dword ptr [__LpCmdLine]
    xor edx, edx
    call _SplitParms_
    mov ecx, dword ptr [esp]
    lea ebp, [eax + 1]
    mov edx, dword ptr [__LpCmdLine]
    mov eax, ebp
    sub ecx, edx
    shl eax, 2
    inc ecx
    mov dword ptr [esp + 4], eax
    add eax, 4
    add eax, ecx
    call _nmalloc_
    mov edx, eax
    test eax, eax
    je initargv_at_0099
    mov esi, dword ptr [__LpCmdLine]
    add eax, ecx
    mov edi, edx
    mov dword ptr [__argv], eax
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
    mov ecx, dword ptr [__argv]
    mov eax, dword ptr [__LpPgmName]
    mov ebx, esp
    mov dword ptr [ecx], eax
    add ecx, 4
    mov eax, edx
    mov edx, ecx
    mov esi, dword ptr [esp + 4]
    call _SplitParms_
    mov edx, dword ptr [__argv]
    add edx, esi
    mov dword ptr [__argc], ebp
    {noimm8s} mov dword ptr [edx], 0
    jmp initargv_at_00a3
initargv_at_0099:
    mov dword ptr [__argv], eax
    mov dword ptr [__argc], eax
initargv_at_00a3:
    mov eax, dword ptr [__argv]
    mov dword ptr [____Argc], ebp
    mov dword ptr [____Argv], eax
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
_SplitParms_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, edx
    mov dword ptr [esp + 4], ebx
    xor ecx, ecx
initargv_at_00cc:
    mov dl, byte ptr [eax]
    cmp dl, 0x20
    je initargv_at_00d8
    cmp dl, 9
    jne initargv_at_00db
initargv_at_00d8:
    inc eax
    jmp initargv_at_00cc
initargv_at_00db:
    test dl, dl
    {disp32} je initargv_at_0196
    cmp dl, 0x22
    jne initargv_at_0127
    inc eax
    mov dword ptr [esp], eax
    mov edx, eax
initargv_at_00ee:
    mov bh, byte ptr [eax]
    cmp bh, 0x22
    {disp32} je initargv_at_015c
    test bh, bh
    {disp32} je initargv_at_015c
    cmp bh, 0x5c
    jne initargv_at_0113
    mov bl, byte ptr [eax + 1]
    cmp bl, 0x22
    je initargv_at_0112
    cmp bl, bh
    jne initargv_at_0113
initargv_at_0112:
    inc eax
initargv_at_0113:
    lea ebx, [eax + 1]
    test esi, esi
    je initargv_at_0123
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    mov eax, ebx
    inc edx
    jmp initargv_at_00ee
initargv_at_0123:
    mov eax, ebx
    jmp initargv_at_00ee
initargv_at_0127:
    mov dword ptr [esp], eax
    mov edx, eax
initargv_at_012c:
    mov bl, byte ptr [eax]
    test bl, bl
    je initargv_at_015c
    cmp bl, 0x20
    je initargv_at_015c
    cmp bl, 9
    je initargv_at_015c
    cmp bl, 0x5c
    jne initargv_at_0148
    cmp byte ptr [eax + 1], 0x22
    jne initargv_at_0148
    inc eax
initargv_at_0148:
    lea ebx, [eax + 1]
    test esi, esi
    je initargv_at_0158
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    mov eax, ebx
    inc edx
    jmp initargv_at_012c
initargv_at_0158:
    mov eax, ebx
    jmp initargv_at_012c
initargv_at_015c:
    lea ebp, [eax + 1]
    lea edi, [ecx + 1]
    test esi, esi
    je initargv_at_0187
    shl ecx, 2
    lea ebx, [esi + ecx]
    mov ecx, dword ptr [esp]
    mov dword ptr [ebx], ecx
    mov bl, byte ptr [eax]
    mov ecx, edi
    test bl, bl
    jne initargv_at_017d
    mov byte ptr [edx], bl
    jmp initargv_at_0196
initargv_at_017d:
    mov eax, ebp
    mov byte ptr [edx], 0
    {disp32} jmp initargv_at_00cc
initargv_at_0187:
    mov dl, byte ptr [eax]
    mov ecx, edi
    test dl, dl
    je initargv_at_0196
    mov eax, ebp
    {disp32} jmp initargv_at_00cc
initargv_at_0196:
    mov edx, dword ptr [esp + 4]
    mov dword ptr [edx], eax
    mov eax, ecx
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
