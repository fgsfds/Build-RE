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
    push esi
    sub esp, 4
    mov ebx, eax
    xor eax, eax
    mov al, byte ptr [ebx]
    xor edx, edx
    call _tolower_
    mov byte ptr [esp], al
    {noimm8s} and eax, 0xff
    cmp eax, 0x72
    je fopen_at_003c
    cmp eax, 0x77
    je fopen_at_003c
    cmp eax, 0x61
    je fopen_at_003c
    {noimm8s} mov eax, 9
    call __set_errno_
    xor eax, eax
    {disp32} jmp fopen_at_00c9
fopen_at_003c:
    xor ecx, ecx
    mov esi, edx
    mov cl, byte ptr [ebx + 1]
    or si, 3
    cmp ecx, 0x2b
    jne fopen_at_0071
    xor eax, eax
    mov edx, esi
    mov al, byte ptr [ebx + 2]
    or si, 0x40
    cmp eax, 0x62
    je fopen_at_006d
    cmp eax, 0x74
    je fopen_at_00ab
    {noimm8s} cmp dword ptr [__fmode], 0x200
fopen_at_006b:
    jne fopen_at_00ab
fopen_at_006d:
    mov edx, esi
    jmp fopen_at_00ab
fopen_at_0071:
    mov eax, edx
    or al, 0x40
    cmp ecx, 0x62
    jne fopen_at_008e
    mov edx, eax
    mov bl, byte ptr [ebx + 2]
    {noimm8s} and ebx, 0xff
    cmp ebx, 0x2b
    jne fopen_at_00ab
    or al, 3
    jmp fopen_at_00a9
fopen_at_008e:
    cmp ecx, 0x74
    jne fopen_at_009d
    xor eax, eax
    mov al, byte ptr [ebx + 2]
    cmp eax, 0x2b
    jmp fopen_at_006b
fopen_at_009d:
    {noimm8s} cmp dword ptr [__fmode], 0x200
    jne fopen_at_00ab
fopen_at_00a9:
    mov edx, eax
fopen_at_00ab:
    xor eax, eax
    mov al, byte ptr [esp]
    cmp eax, 0x77
    jne fopen_at_00ba
    or dl, 2
    jmp fopen_at_00c7
fopen_at_00ba:
    cmp eax, 0x61
    jne fopen_at_00c4
    or dl, 0x82
    jmp fopen_at_00c7
fopen_at_00c4:
    or dl, 1
fopen_at_00c7:
    mov eax, edx
fopen_at_00c9:
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__doopen_:
    push esi
    mov esi, eax
    mov al, dl
    mov edx, ecx
    mov ecx, dword ptr [esp + 8]
    and byte ptr [ecx + 0xc], 0xfc
    or dword ptr [ecx + 0xc], ebx
    {noimm8s} and eax, 0xff
    call _tolower_
    {noimm8s} and eax, 0xff
    cmp eax, 0x72
    jne fopen_at_0114
    xor eax, eax
    test bl, 2
    je fopen_at_0103
    {noimm8s} mov eax, 2
fopen_at_0103:
    test bl, 0x40
    je fopen_at_010d
    or ah, 2
    jmp fopen_at_0110
fopen_at_010d:
    or ah, 1
fopen_at_0110:
    push 0
    jmp fopen_at_013f
fopen_at_0114:
    test bl, 1
    setne al
    {noimm8s} and eax, 0xff
    add eax, 0x21
    test bl, 0x80
    je fopen_at_012b
    or al, 0x10
    jmp fopen_at_012d
fopen_at_012b:
    or al, 0x40
fopen_at_012d:
    test bl, 0x40
    je fopen_at_0137
    or ah, 2
    jmp fopen_at_013a
fopen_at_0137:
    or ah, 1
fopen_at_013a:
    {noimm8s} push 0x180
fopen_at_013f:
    push edx
    push eax
    push esi
    call sopen_
    add esp, 0x10
    mov dword ptr [ecx + 0x10], eax
    cmp dword ptr [ecx + 0x10], -1
    jne fopen_at_0160
    mov eax, ecx
    call __freefp_
    xor eax, eax
    pop esi
    {noimm8s} ret 4
fopen_at_0160:
    {noimm8s} mov dword ptr [ecx + 4], 0
    {noimm8s} mov dword ptr [ecx + 8], 0
    {noimm8s} mov dword ptr [ecx + 0x14], 0
    test bl, 0x80
    je fopen_at_0188
    {noimm8s} mov ebx, 2
    mov eax, ecx
    xor edx, edx
    call fseek_
fopen_at_0188:
    mov eax, ecx
    call __chktty_
    mov eax, ecx
    pop esi
    {noimm8s} ret 4
_fsopen_:
    push ecx
    push esi
    push edi
    mov esi, eax
    mov ecx, ebx
    mov eax, edx
    call __open_flags_
    mov ebx, eax
    test eax, eax
    je fopen_at_01ca
    xor eax, eax
    call __allocfp_
    mov edi, eax
    test eax, eax
    je fopen_at_01c8
    push eax
    mov dl, byte ptr [edx]
    {noimm8s} and edx, 0xff
    mov eax, esi
    call __doopen_
    mov edi, eax
fopen_at_01c8:
    mov eax, edi
fopen_at_01ca:
    pop edi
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
fopen_at_01e2:
    test eax, eax
    je fopen_at_0209
    mov edx, dword ptr [eax + 4]
    cmp ebx, edx
    jne fopen_at_0205
    test byte ptr [edx + 0xc], 3
    je fopen_at_01ff
    {noimm8s} mov edx, 1
    mov eax, ebx
    call __doclose_
fopen_at_01ff:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
fopen_at_0205:
    mov eax, dword ptr [eax]
    jmp fopen_at_01e2
fopen_at_0209:
    {noimm8s} mov edx, OFFSET FLAT:___ClosedStreams
fopen_at_020e:
    mov eax, dword ptr [edx]
    test eax, eax
    je fopen_at_0230
    cmp ebx, dword ptr [eax + 4]
    jne fopen_at_022c
    mov ecx, dword ptr [eax]
    mov dword ptr [edx], ecx
    mov edx, dword ptr [___OpenStreams]
    mov dword ptr [___OpenStreams], eax
    mov dword ptr [eax], edx
    jmp fopen_at_01ff
fopen_at_022c:
    mov edx, eax
    jmp fopen_at_020e
fopen_at_0230:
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
    push edi
    mov edi, eax
    mov eax, edx
    call __open_flags_
    mov esi, eax
    test eax, eax
    je fopen_at_027e
    mov eax, ebx
    call close_file_
    mov ebx, eax
    test eax, eax
    je fopen_at_027c
    {noimm8s} and dword ptr [eax + 0xc], 0x4000
    push eax
    mov dl, byte ptr [edx]
    {noimm8s} and edx, 0xff
    mov ebx, esi
    mov eax, edi
    xor ecx, ecx
    call __doopen_
    mov ebx, eax
fopen_at_027c:
    mov eax, ebx
fopen_at_027e:
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
