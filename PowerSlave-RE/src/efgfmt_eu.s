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
    sub esp, 8
    mov esi, eax
    mov edi, ebx
    mov eax, edx
    mov ebx, ds
    {noimm8s} mov dword ptr [edi + 0xc], 0
    mov ecx, esi
    mov dl, byte ptr [edi + 0x15]
    xor ebp, ebp
    cmp dl, 0x47
    jb efgfmt_at_003f
    jbe efgfmt_at_004c
    cmp dl, 0x66
    jb efgfmt_at_0035
    jbe efgfmt_at_0061
    cmp dl, 0x67
    je efgfmt_at_004c
    {disp32} jmp efgfmt_at_00fd
efgfmt_at_0035:
    cmp dl, 0x65
    je efgfmt_at_005c
    {disp32} jmp efgfmt_at_00fd
efgfmt_at_003f:
    cmp dl, 0x45
    {disp32} jb efgfmt_at_00fd
    jbe efgfmt_at_005c
    jmp efgfmt_at_0061
efgfmt_at_004c:
    cmp dword ptr [edi + 8], 0
    jne efgfmt_at_0059
    {noimm8s} mov dword ptr [edi + 8], 1
efgfmt_at_0059:
    sub dl, 2
efgfmt_at_005c:
    {noimm8s} mov ebp, 1
efgfmt_at_0061:
    mov ecx, dword ptr [eax]
    add ecx, 8
    mov dword ptr [eax], ecx
    mov eax, dword ptr [ecx - 8]
    mov dword ptr [esp], eax
    mov eax, dword ptr [ecx - 4]
    mov dword ptr [esp + 4], eax
    cmp dword ptr [edi + 8], 1
    jle efgfmt_at_009a
    mov eax, esp
    call __HasLeadingZero_
    test eax, eax
    je efgfmt_at_009a
    xor eax, eax
    mov al, byte ptr [edi + 0x15]
    cmp eax, 0x67
    je efgfmt_at_0095
    cmp eax, 0x47
    jne efgfmt_at_009a
efgfmt_at_0095:
    dec dword ptr [edi + 8]
    jmp efgfmt_at_00a7
efgfmt_at_009a:
    cmp dword ptr [edi + 8], -1
    jne efgfmt_at_00a7
    {noimm8s} mov dword ptr [edi + 8], 6
efgfmt_at_00a7:
    mov al, byte ptr [edi + 0x15]
    and al, 0x5f
    {noimm8s} and eax, 0xff
    push eax
    xor eax, eax
    mov al, dl
    push eax
    push 3
    push ebp
    mov ebx, dword ptr [edi + 8]
    xor ecx, ecx
    push 0x27
    lea edx, [esp + 0x14]
    mov eax, esi
    call _FtoS_
    xor eax, eax
    mov al, byte ptr [esi]
    cmp eax, 0x2a
    jne efgfmt_at_00d9
    mov byte ptr [edi + 0x16], 0x2a
efgfmt_at_00d9:
    mov byte ptr [esi + 0x27], 0
efgfmt_at_00dd:
    xor eax, eax
    mov al, byte ptr [esi]
    cmp eax, 0x20
    jne efgfmt_at_00e9
    inc esi
    jmp efgfmt_at_00dd
efgfmt_at_00e9:
    mov edx, edi
    mov eax, esi
    call forcedecpt_
    mov ebx, ds
    mov ecx, esi
    {noimm8s} mov dword ptr [edi + 8], 0xffffffff
efgfmt_at_00fd:
    mov edx, ebx
    mov eax, ecx
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
forcedecpt_:
    push ebx
    mov ebx, edx
    mov dl, byte ptr [edx + 0x14]
    and dl, 1
    {noimm8s} and edx, 0xff
    jne efgfmt_at_0166
efgfmt_at_011a:
    cmp byte ptr [eax], 0
    je efgfmt_at_0130
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x65
    je efgfmt_at_0130
    cmp edx, 0x45
    je efgfmt_at_0130
    inc eax
    jmp efgfmt_at_011a
efgfmt_at_0130:
    mov edx, eax
    mov bl, byte ptr [ebx + 0x15]
    {noimm8s} and ebx, 0xff
    dec eax
    cmp ebx, 0x47
    je efgfmt_at_0146
    cmp ebx, 0x67
    jne efgfmt_at_0152
efgfmt_at_0146:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x30
    jne efgfmt_at_0152
    dec eax
    jmp efgfmt_at_0146
efgfmt_at_0152:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x2e
    je efgfmt_at_015c
    inc eax
efgfmt_at_015c:
    mov bl, byte ptr [edx]
    inc edx
    mov byte ptr [eax], bl
    inc eax
    test bl, bl
    jne efgfmt_at_015c
efgfmt_at_0166:
    pop ebx
    ret
ps_module_end:
