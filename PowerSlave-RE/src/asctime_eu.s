# Reconstructed asctime module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
convDec_:
    push ecx
    push esi
    push edi
    sub esp, 8
    mov edi, edx
    {noimm8s} mov ecx, 0xa
    mov esi, esp
    cdq
    idiv ecx
    mov dword ptr [esi], eax
    mov dword ptr [esi + 4], edx
    mov dl, byte ptr [esp]
    lea eax, [ebx + edi]
    add dl, 0x30
    mov byte ptr [eax], dl
    mov bl, byte ptr [esp + 4]
    add bl, 0x30
    mov byte ptr [eax + 1], bl
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
_asctime_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 8
    mov ecx, eax
    mov edi, edx
    mov eax, dword ptr [eax + 0x18]
    mov dl, byte ptr [eax + __IsTable + 296]
    mov byte ptr [edi], dl
    mov dl, byte ptr [eax + __IsTable + 303]
    mov byte ptr [edi + 1], dl
    mov al, byte ptr [eax + __IsTable + 310]
    mov byte ptr [edi + 3], 0x20
    mov byte ptr [edi + 2], al
    mov eax, dword ptr [ecx + 0x10]
    mov dl, byte ptr [eax + __IsTable + 260]
    mov byte ptr [edi + 4], dl
    mov dl, byte ptr [eax + __IsTable + 272]
    mov byte ptr [edi + 5], dl
    mov al, byte ptr [eax + __IsTable + 284]
    mov byte ptr [edi + 7], 0x20
    mov ebx, edi
    mov byte ptr [edi + 6], al
    {noimm8s} mov edx, 8
    mov eax, dword ptr [ecx + 0xc]
    call convDec_
    xor eax, eax
    mov al, byte ptr [edi + 8]
    cmp eax, 0x30
    jne asctime_at_009e
    mov byte ptr [edi + 8], 0x20
asctime_at_009e:
    {noimm8s} mov edx, 0xb
    mov byte ptr [edi + 0xa], 0x20
    mov ebx, edi
    mov eax, dword ptr [ecx + 8]
    call convDec_
    {noimm8s} mov edx, 0xe
    mov byte ptr [edi + 0xd], 0x3a
    mov ebx, edi
    mov eax, dword ptr [ecx + 4]
    call convDec_
    {noimm8s} mov edx, 0x11
    mov byte ptr [edi + 0x10], 0x3a
    mov ebx, edi
    mov eax, dword ptr [ecx]
    call convDec_
    mov byte ptr [edi + 0x13], 0x20
    mov esi, esp
    mov eax, dword ptr [ecx + 0x14]
    {noimm8s} mov ecx, 0x64
    mov ebx, edi
    cdq
    idiv ecx
    mov dword ptr [esi], eax
    mov dword ptr [esi + 4], edx
    mov eax, dword ptr [esp]
    {noimm8s} mov edx, 0x14
    add eax, 0x13
    call convDec_
    {noimm8s} mov edx, 0x16
    mov eax, dword ptr [esp + 4]
    mov ebx, edi
    call convDec_
    mov byte ptr [edi + 0x18], 0xa
    mov eax, edi
    mov byte ptr [edi + 0x19], 0
    add esp, 8
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
_ctime_:
    push ebx
    sub esp, 0x24
    mov ebx, edx
    mov edx, esp
    call _localtime_
    mov edx, ebx
    call _asctime_
    add esp, 0x24
    pop ebx
    ret
ctime_:
    call localtime_
asctime_:
    push edx
    {noimm8s} mov edx, OFFSET FLAT:_result
    call _asctime_
    pop edx
    ret
ps_module_end:
