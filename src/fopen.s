# Reconstructed fopen module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__open_flags_:
    push ebx
    push ecx
    push edx
    sub esp, 4
    mov edx, eax
    xor eax, eax
    mov al, byte ptr [edx]
    xor ebx, ebx
    call _tolower_
    mov byte ptr [esp], al
    cmp al, 0x72
    je fopen_at_0033
    cmp al, 0x77
    je fopen_at_0033
    cmp al, 0x61
    je fopen_at_0033
    {noimm8s} mov eax, 9
    call __set_errno_
    xor eax, eax
    {disp32} jmp fopen_at_00ad
fopen_at_0033:
    mov eax, ebx
    mov cl, byte ptr [edx + 1]
    or al, 3
    cmp cl, 0x2b
    jne fopen_at_0060
    mov ebx, eax
    mov cl, byte ptr [edx + 2]
    or al, 0x40
    cmp cl, 0x62
    je fopen_at_005c
    cmp cl, 0x74
    je fopen_at_0093
    {noimm8s} cmp dword ptr [__fmode], 0x200
fopen_at_005a:
    jne fopen_at_0093
fopen_at_005c:
    mov ebx, eax
    jmp fopen_at_0093
fopen_at_0060:
    mov ecx, ebx
    or cl, 0x40
    cmp byte ptr [edx + 1], 0x62
    jne fopen_at_0079
    mov al, byte ptr [edx + 2]
    mov ebx, ecx
    cmp al, 0x2b
    jne fopen_at_0093
    or cl, 3
    jmp fopen_at_0091
fopen_at_0079:
    cmp byte ptr [edx + 1], 0x74
    jne fopen_at_0085
    cmp byte ptr [edx + 2], 0x2b
    jmp fopen_at_005a
fopen_at_0085:
    {noimm8s} cmp dword ptr [__fmode], 0x200
    jne fopen_at_0093
fopen_at_0091:
    mov ebx, ecx
fopen_at_0093:
    mov al, byte ptr [esp]
    cmp al, 0x77
    jne fopen_at_009f
    or bl, 2
    jmp fopen_at_00ab
fopen_at_009f:
    cmp al, 0x61
    jne fopen_at_00a8
    or bl, 0x82
    jmp fopen_at_00ab
fopen_at_00a8:
    or bl, 1
fopen_at_00ab:
    mov eax, ebx
fopen_at_00ad:
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
__doopen_:
    push esi
    push edi
    mov esi, eax
    and byte ptr [ecx + 0xc], 0xfc
    mov eax, edx
    call __open_flags_
    mov edi, dword ptr [ecx + 0xc]
    or edi, eax
    xor eax, eax
    mov dword ptr [ecx + 0xc], edi
    mov al, byte ptr [edx]
    call _tolower_
    mov dl, al
    cmp al, 0x72
    jne fopen_at_00fb
    mov dh, byte ptr [ecx + 0xc]
    xor eax, eax
    test dh, 2
    je fopen_at_00e9
    {noimm8s} mov eax, 2
fopen_at_00e9:
    test byte ptr [ecx + 0xc], 0x40
    je fopen_at_00f4
    or ah, 2
    jmp fopen_at_00f7
fopen_at_00f4:
    or ah, 1
fopen_at_00f7:
    push 0
    jmp fopen_at_0128
fopen_at_00fb:
    test byte ptr [ecx + 0xc], 1
    setne al
    {noimm8s} and eax, 0xff
    add eax, 0x21
    cmp dl, 0x61
    jne fopen_at_0113
    or al, 0x10
    jmp fopen_at_0115
fopen_at_0113:
    or al, 0x40
fopen_at_0115:
    test byte ptr [ecx + 0xc], 0x40
    je fopen_at_0120
    or ah, 2
    jmp fopen_at_0123
fopen_at_0120:
    or ah, 1
fopen_at_0123:
    {noimm8s} push 0x180
fopen_at_0128:
    push ebx
    push eax
    push esi
    call sopen_
    add esp, 0x10
    mov dword ptr [ecx + 0x10], eax
    cmp dword ptr [ecx + 0x10], -1
    jne fopen_at_0148
    mov eax, ecx
    call __freefp_
    xor eax, eax
    pop edi
    pop esi
    ret
fopen_at_0148:
    {noimm8s} mov dword ptr [ecx + 4], 0
    {noimm8s} mov dword ptr [ecx + 8], 0
    {noimm8s} mov dword ptr [ecx + 0x14], 0
    cmp dl, 0x61
    jne fopen_at_0170
    {noimm8s} mov ebx, 2
    mov eax, ecx
    xor edx, edx
    call fseek_
fopen_at_0170:
    mov eax, ecx
    call __chktty_
    mov eax, ecx
    pop edi
    pop esi
    ret
_fsopen_:
    push ecx
    push esi
    mov esi, eax
    xor eax, eax
    call __allocfp_
    mov ecx, eax
    test eax, eax
    je fopen_at_0194
    mov eax, esi
    call __doopen_
fopen_at_0194:
    pop esi
    pop ecx
    ret
fopen_:
    push ebx
    xor ebx, ebx
    call _fsopen_
    pop ebx
    ret
close_file_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    mov eax, dword ptr [___OpenStreams]
fopen_at_01ab:
    test eax, eax
    je fopen_at_01d2
    mov edx, dword ptr [eax + 4]
    cmp ebx, edx
    jne fopen_at_01ce
    test byte ptr [edx + 0xc], 3
    je fopen_at_01c8
    mov eax, edx
    {noimm8s} mov edx, 1
    call __doclose_
fopen_at_01c8:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
fopen_at_01ce:
    mov eax, dword ptr [eax]
    jmp fopen_at_01ab
fopen_at_01d2:
    {noimm8s} mov edx, OFFSET FLAT:___ClosedStreams
fopen_at_01d7:
    mov eax, dword ptr [edx]
    test eax, eax
    je fopen_at_01f9
    cmp ebx, dword ptr [eax + 4]
    jne fopen_at_01f5
    mov ecx, dword ptr [eax]
    mov dword ptr [edx], ecx
    mov edx, dword ptr [___OpenStreams]
    mov dword ptr [___OpenStreams], eax
    mov dword ptr [eax], edx
    jmp fopen_at_01c8
fopen_at_01f5:
    mov edx, eax
    jmp fopen_at_01d7
fopen_at_01f9:
    {noimm8s} mov eax, 4
    call __set_errno_
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
freopen_:
    push ecx
    push esi
    mov esi, eax
    mov eax, ebx
    call close_file_
    mov ecx, eax
    test eax, eax
    je fopen_at_022a
    {noimm8s} and dword ptr [eax + 0xc], 0x4000
    mov eax, esi
    xor ebx, ebx
    call __doopen_
fopen_at_022a:
    pop esi
    pop ecx
    ret
ps_module_end:
