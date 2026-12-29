# Reconstructed fgetc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fgetc_:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, eax
    test byte ptr [eax + 0xc], 1
    jne fgetc_at_0026
    {noimm8s} mov eax, 4
    call __set_errno_
    mov bl, byte ptr [edx + 0xc]
    or bl, 0x20
    {noimm8s} mov eax, 0xffffffff
    mov byte ptr [edx + 0xc], bl
    jmp fgetc_at_0046
fgetc_at_0026:
    mov ebx, dword ptr [edx + 4]
    dec ebx
    mov dword ptr [edx + 4], ebx
    test ebx, ebx
    jge fgetc_at_003a
    mov eax, edx
    call __filbuf_
    jmp fgetc_at_0046
fgetc_at_003a:
    mov ebx, dword ptr [edx]
    mov al, byte ptr [ebx]
    inc ebx
    {noimm8s} and eax, 0xff
    mov dword ptr [edx], ebx
fgetc_at_0046:
    test byte ptr [edx + 0xc], 0x40
    jne fgetc_at_0084
    cmp eax, 0xd
    jne fgetc_at_0071
    mov esi, dword ptr [edx + 4]
    dec esi
    mov dword ptr [edx + 4], esi
    test esi, esi
    jge fgetc_at_0065
    mov eax, edx
    call __filbuf_
    jmp fgetc_at_0071
fgetc_at_0065:
    mov ebx, dword ptr [edx]
    mov al, byte ptr [ebx]
    inc ebx
    {noimm8s} and eax, 0xff
    mov dword ptr [edx], ebx
fgetc_at_0071:
    cmp eax, 0x1a
    jne fgetc_at_0084
    mov cl, byte ptr [edx + 0xc]
    or cl, 0x10
    {noimm8s} mov eax, 0xffffffff
    mov byte ptr [edx + 0xc], cl
fgetc_at_0084:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__filbuf_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    call __fill_buffer_
    test eax, eax
    jne fgetc_at_00a0
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ecx
    pop ebx
    ret
fgetc_at_00a0:
    mov ebx, dword ptr [edx + 4]
    mov ecx, dword ptr [edx]
    dec ebx
    inc ecx
    mov dword ptr [edx + 4], ebx
    mov dword ptr [edx], ecx
    mov al, byte ptr [ecx - 1]
    {noimm8s} and eax, 0xff
    pop edx
    pop ecx
    pop ebx
    ret
__fill_buffer_:
    push ebx
    push ecx
    push edx
    push esi
    mov ecx, eax
    cmp dword ptr [eax + 8], 0
    jne fgetc_at_00c9
    call __ioalloc_
fgetc_at_00c9:
    mov ah, byte ptr [ecx + 0xd]
    test ah, 0x20
    je fgetc_at_00e0
    test ah, 6
    je fgetc_at_00e0
    {noimm8s} mov eax, 0x2000
    call __flushall_
fgetc_at_00e0:
    mov edx, dword ptr [ecx + 8]
    mov dword ptr [ecx], edx
    mov dh, byte ptr [ecx + 0xc]
    mov eax, dword ptr [ecx + 0xc]
    and dh, 0xfb
    {noimm8s} and eax, 0x2400
    mov byte ptr [ecx + 0xc], dh
    {noimm8s} cmp eax, 0x2400
    jne fgetc_at_0120
    mov ebx, dword ptr [ecx + 0x10]
    test ebx, ebx
    jne fgetc_at_0120
    mov dword ptr [ecx + 4], ebx
    call getche_
    mov edx, eax
    cmp eax, -1
    je fgetc_at_013d
    mov eax, dword ptr [ecx]
    mov byte ptr [eax], dl
    {noimm8s} mov dword ptr [ecx + 4], 1
    jmp fgetc_at_013d
fgetc_at_0120:
    test byte ptr [ecx + 0xd], 4
    je fgetc_at_012d
    {noimm8s} mov ebx, 1
    jmp fgetc_at_0130
fgetc_at_012d:
    mov ebx, dword ptr [ecx + 0x14]
fgetc_at_0130:
    mov edx, dword ptr [ecx]
    mov eax, dword ptr [ecx + 0x10]
    call __qread_
    mov dword ptr [ecx + 4], eax
fgetc_at_013d:
    mov esi, dword ptr [ecx + 4]
    test esi, esi
    jg fgetc_at_015c
    jne fgetc_at_014c
    or byte ptr [ecx + 0xc], 0x10
    jmp fgetc_at_015c
fgetc_at_014c:
    mov bh, byte ptr [ecx + 0xc]
    {noimm8s} mov dword ptr [ecx + 4], 0
    or bh, 0x20
    mov byte ptr [ecx + 0xc], bh
fgetc_at_015c:
    mov eax, dword ptr [ecx + 4]
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
