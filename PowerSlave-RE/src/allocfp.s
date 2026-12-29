# Reconstructed allocfp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__allocfp_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov esi, dword ptr [___ClosedStreams]
    test esi, esi
    je allocfp_at_0028
    mov ecx, dword ptr [esi + 4]
    mov edi, dword ptr [ecx + 0xc]
    mov eax, dword ptr [esi]
    {noimm8s} and edi, 0x4003
    mov dword ptr [___ClosedStreams], eax
    or di, 3
    jmp allocfp_at_0071
allocfp_at_0028:
    {noimm8s} mov ecx, OFFSET FLAT:___iob
    jmp allocfp_at_004f
allocfp_at_002f:
    test byte ptr [ecx + 0xc], 3
    jne allocfp_at_004c
    {noimm8s} mov eax, 8
    call _nmalloc_
    mov esi, eax
    test eax, eax
    je allocfp_at_0096
    {noimm8s} mov edi, 3
    jmp allocfp_at_0071
allocfp_at_004c:
    add ecx, 0x1a
allocfp_at_004f:
    {noimm8s} cmp ecx, OFFSET FLAT:___tmpfnext
    jb allocfp_at_002f
    {noimm8s} mov eax, 0x22
    {noimm8s} mov edi, 0x4003
    call _nmalloc_
    mov ecx, eax
    mov esi, eax
    test eax, eax
    je allocfp_at_0096
    lea ecx, [eax + 8]
allocfp_at_0071:
    {noimm8s} mov ebx, 0x1a
    mov eax, ecx
    xor edx, edx
    call memset_
    mov dword ptr [ecx + 0xc], edi
    mov eax, dword ptr [___OpenStreams]
    mov dword ptr [esi + 4], ecx
    mov dword ptr [___OpenStreams], esi
    mov dword ptr [esi], eax
    mov eax, ecx
    jmp allocfp_at_00a2
allocfp_at_0096:
    {noimm8s} mov eax, 5
    call __set_errno_
    xor eax, eax
allocfp_at_00a2:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__freefp_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    {noimm8s} mov edx, OFFSET FLAT:___OpenStreams
allocfp_at_00b2:
    mov eax, dword ptr [edx]
    test eax, eax
    je allocfp_at_00dd
    mov ecx, dword ptr [eax + 4]
    cmp ebx, ecx
    je allocfp_at_00c3
    mov edx, eax
    jmp allocfp_at_00b2
allocfp_at_00c3:
    mov cl, byte ptr [ecx + 0xc]
    or cl, 3
    mov byte ptr [ebx + 0xc], cl
    mov ebx, dword ptr [eax]
    mov dword ptr [edx], ebx
    mov edx, dword ptr [___ClosedStreams]
    mov dword ptr [___ClosedStreams], eax
    mov dword ptr [eax], edx
allocfp_at_00dd:
    pop edx
    pop ecx
    pop ebx
    ret
__purgefp_:
    push edx
allocfp_at_00e2:
    mov edx, dword ptr [___ClosedStreams]
    test edx, edx
    je allocfp_at_00fd
    mov eax, edx
    mov edx, dword ptr [edx]
    call _nfree_
    mov dword ptr [___ClosedStreams], edx
    jmp allocfp_at_00e2
allocfp_at_00fd:
    pop edx
    ret
ps_module_end:
