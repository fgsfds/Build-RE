# Reconstructed fclose module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fclose_:
    push ebx
    push edx
    mov ebx, eax
    mov eax, dword ptr [___OpenStreams]
fclose_at_0009:
    test eax, eax
    jne fclose_at_0015
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ebx
    ret
fclose_at_0015:
    cmp ebx, dword ptr [eax + 4]
    je fclose_at_001e
    mov eax, dword ptr [eax]
    jmp fclose_at_0009
fclose_at_001e:
    {noimm8s} mov edx, 1
    mov eax, ebx
    call __shutdown_stream_
    pop edx
    pop ebx
    ret
__shutdown_stream_:
    push ebx
    mov ebx, eax
    call __doclose_
    mov edx, eax
    mov eax, ebx
    call __freefp_
    mov eax, edx
    pop ebx
    ret
__hex_:
    add eax, 0x30
    cmp eax, 0x39
    jle fclose_at_004d
    add eax, 0x27
fclose_at_004d:
    ret
__MkTmpFile_:
    push ebx
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov edi, edx
    call getpid_
    mov ebx, eax
    lea edx, [ecx + 4]
    mov byte ptr [ecx], 0x74
    mov esi, ecx
fclose_at_0065:
    mov eax, ebx
    and eax, 0xf
    call __hex_
    mov byte ptr [edx], al
    dec edx
    shr ebx, 4
    cmp edx, esi
    jne fclose_at_0065
    mov eax, edi
    sar eax, 4
    and eax, 0xf
    mov byte ptr [ecx + 5], 0x5f
    call __hex_
    mov byte ptr [ecx + 6], al
    mov eax, edi
    and eax, 0xf
    call __hex_
    mov byte ptr [ecx + 8], 0x2e
    mov byte ptr [ecx + 9], 0x74
    mov byte ptr [ecx + 0xa], 0x6d
    mov byte ptr [ecx + 0xb], 0x70
    mov byte ptr [ecx + 0xc], 0
    mov byte ptr [ecx + 7], al
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
__doclose_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov ecx, eax
    mov edi, edx
    cmp dword ptr [eax + 0xc], 0
    jne fclose_at_00cf
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp fclose_at_013a
fclose_at_00cf:
    mov ah, byte ptr [eax + 0xd]
    xor esi, esi
    test ah, 0x10
    je fclose_at_00e2
    mov eax, ecx
    call __flush_
    mov esi, eax
fclose_at_00e2:
    mov eax, ecx
    call ftell_
    cmp eax, -1
    je fclose_at_00fc
    mov edx, eax
    mov ebp, dword ptr [ecx + 0x10]
    xor ebx, ebx
    mov eax, ebp
    call _lseek_
fclose_at_00fc:
    test edi, edi
    je fclose_at_010a
    mov eax, dword ptr [ecx + 0x10]
    call __close_
    or esi, eax
fclose_at_010a:
    test byte ptr [ecx + 0xc], 8
    je fclose_at_011f
    mov eax, dword ptr [ecx + 8]
    call _nfree_
    {noimm8s} mov dword ptr [ecx + 8], 0
fclose_at_011f:
    test byte ptr [ecx + 0xd], 8
    je fclose_at_0138
    xor edx, edx
    mov eax, esp
    mov dl, byte ptr [ecx + 0x19]
    call __MkTmpFile_
    mov eax, esp
    call remove_
fclose_at_0138:
    mov eax, esi
fclose_at_013a:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
