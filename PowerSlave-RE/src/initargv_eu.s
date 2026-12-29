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
    sub esp, 0xc
    mov ebx, esp
    mov eax, dword ptr [__LpCmdLine]
    xor edx, edx
    call _SplitParms_
    mov ecx, dword ptr [esp]
    inc eax
    mov edx, dword ptr [__LpCmdLine]
    mov dword ptr [esp + 8], eax
    sub ecx, edx
    shl eax, 2
    inc ecx
    mov dword ptr [esp + 4], eax
    add eax, 4
    add eax, ecx
    call _nmalloc_
    mov ebp, eax
    test eax, eax
    je initargv_at_009a
    mov ebx, esp
    mov esi, dword ptr [__LpCmdLine]
    add eax, ecx
    mov edi, ebp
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
    lea edx, [ecx + 4]
    mov dword ptr [ecx], eax
    mov eax, ebp
    mov esi, dword ptr [esp + 4]
    call _SplitParms_
    mov ecx, dword ptr [__argv]
    mov eax, dword ptr [esp + 8]
    add ecx, esi
    mov dword ptr [__argc], eax
    {noimm8s} mov dword ptr [ecx], 0
    jmp initargv_at_00a4
initargv_at_009a:
    mov dword ptr [__argv], eax
    mov dword ptr [__argc], eax
initargv_at_00a4:
    mov eax, dword ptr [esp + 8]
    mov dword ptr [____Argc], eax
    mov eax, dword ptr [__argv]
    mov dword ptr [____Argv], eax
    add esp, 0xc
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
    mov dword ptr [esp], ebx
    xor edi, edi
initargv_at_00cf:
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x20
    je initargv_at_00dd
    cmp edx, 9
    jne initargv_at_00e0
initargv_at_00dd:
    inc eax
    jmp initargv_at_00cf
initargv_at_00e0:
    test dl, dl
    {disp32} je initargv_at_01a5
    cmp edx, 0x22
    jne initargv_at_0130
    inc eax
    mov ebp, eax
    mov edx, eax
initargv_at_00f2:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x22
    {disp32} je initargv_at_016b
    test bl, bl
    {disp32} je initargv_at_016b
    cmp ebx, 0x5c
    jne initargv_at_011c
    xor ebx, ebx
    mov bl, byte ptr [eax + 1]
    cmp ebx, 0x22
    je initargv_at_011b
    cmp ebx, 0x5c
    jne initargv_at_011c
initargv_at_011b:
    inc eax
initargv_at_011c:
    lea ebx, [eax + 1]
    test esi, esi
    je initargv_at_012c
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    mov eax, ebx
    inc edx
    jmp initargv_at_00f2
initargv_at_012c:
    mov eax, ebx
    jmp initargv_at_00f2
initargv_at_0130:
    mov ebp, eax
    mov edx, eax
initargv_at_0134:
    cmp byte ptr [eax], 0
    je initargv_at_016b
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x20
    je initargv_at_016b
    cmp ebx, 9
    je initargv_at_016b
    cmp ebx, 0x5c
    jne initargv_at_0157
    xor ebx, ebx
    mov bl, byte ptr [eax + 1]
    cmp ebx, 0x22
    jne initargv_at_0157
    inc eax
initargv_at_0157:
    lea ebx, [eax + 1]
    test esi, esi
    je initargv_at_0167
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    mov eax, ebx
    inc edx
    jmp initargv_at_0134
initargv_at_0167:
    mov eax, ebx
    jmp initargv_at_0134
initargv_at_016b:
    lea ebx, [eax + 1]
    mov dword ptr [esp + 4], ebx
    lea ebx, [edi + 1]
    test esi, esi
    je initargv_at_0194
    mov dword ptr [esi + edi*4], ebp
    mov edi, ebx
    mov bl, byte ptr [eax]
    test bl, bl
    jne initargv_at_0188
    mov byte ptr [edx], bl
    jmp initargv_at_01a5
initargv_at_0188:
    mov eax, dword ptr [esp + 4]
    mov byte ptr [edx], 0
    {disp32} jmp initargv_at_00cf
initargv_at_0194:
    mov ch, byte ptr [eax]
    mov edi, ebx
    test ch, ch
    je initargv_at_01a5
    mov eax, dword ptr [esp + 4]
    {disp32} jmp initargv_at_00cf
initargv_at_01a5:
    mov edx, dword ptr [esp]
    mov dword ptr [edx], eax
    mov eax, edi
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
