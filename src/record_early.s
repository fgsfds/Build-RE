# Reconstructed record.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
GetRecord_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} cmp dword ptr [_record_index], 0x4000
    jl record_at_004a
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_record_buffer
    xor ebx, ebx
    mov ecx, dword ptr [_record_file]
    mov dword ptr [_record_index], ebx
    {noimm8s} mov ebx, 0x4000
    call fread_
    {noimm8s} cmp eax, 0x4000
    jl record_at_0045
    {noimm8s} mov dword ptr [_record_limit], 0xffffffff
    jmp record_at_004a
record_at_0045:
    mov dword ptr [_record_limit], eax
record_at_004a:
    mov esi, dword ptr [_record_limit]
    test esi, esi
    jle record_at_0065
    cmp esi, dword ptr [_record_index]
    jg record_at_0065
    {noimm8s} mov word ptr [_record_mode], 3
record_at_0065:
    mov eax, dword ptr [_record_index]
    inc eax
    mov dl, byte ptr [eax + _PlayerCount + 1]
    mov dword ptr [_record_index], eax
    mov al, dl
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
PutRecord_:
    push ebx
    push ecx
    push edx
    sub esp, 4
    mov byte ptr [esp], al
    {noimm8s} cmp dword ptr [_record_index], 0x4000
    jl record_at_00b4
    {noimm8s} mov edx, 0x4000
    {noimm8s} mov eax, OFFSET FLAT:_record_buffer
    xor ebx, ebx
    mov ecx, dword ptr [_record_file]
    mov dword ptr [_record_index], ebx
    {noimm8s} mov ebx, 1
    call fwrite_
record_at_00b4:
    mov eax, dword ptr [_record_index]
    inc eax
    mov cl, byte ptr [esp]
    mov byte ptr [eax + _PlayerCount + 1], cl
    mov dword ptr [_record_index], eax
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
OpenRecord_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebx, eax
    mov esi, edx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1336
    call fopen_
    mov dword ptr [_record_file], eax
    test eax, eax
    jne record_at_0156
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1339
    mov eax, ebx
    call fopen_
    mov dword ptr [_record_file], eax
    test eax, eax
    jne record_at_0107
record_at_0100:
    xor eax, eax
    {disp32} jmp record_at_01ac
record_at_0107:
    {noimm8s} mov edi, 0x4c4f424f
    {noimm8s} mov edx, 6
    mov dword ptr [_record_head], edi
    mov ecx, eax
    mov bx, word ptr [esi]
    {noimm8s} mov eax, OFFSET FLAT:_record_head
    mov word ptr [_record_head + 4], bx
    {noimm8s} mov ebx, 1
    call fwrite_
    test eax, eax
    je record_at_0100
    {noimm8s} mov eax, 0xffffffff
    xor ebp, ebp
    {noimm8s} mov ebx, 1
    mov dword ptr [_record_index], ebp
    mov dword ptr [_record_limit], eax
    mov word ptr [_record_mode], bx
    jmp record_at_01a7
record_at_0156:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 6
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_record_head
    call fread_
    test eax, eax
    je record_at_0100
    {noimm8s} cmp dword ptr [_record_head], 0x4c4f424f
    jne record_at_0100
    {noimm8s} mov ebx, 0x4000
    mov ax, word ptr [_record_head + 4]
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [esi], ax
    {noimm8s} mov edx, 2
    mov dword ptr [_record_index], ebx
    mov dword ptr [_record_limit], ecx
    mov word ptr [_record_mode], dx
record_at_01a7:
    {noimm8s} mov eax, 1
record_at_01ac:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ExecRecord_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    movsx eax, word ptr [_record_mode]
    cmp eax, 2
    jne record_at_01e3
    xor edx, edx
    jmp record_at_01d5
record_at_01c9:
    call GetRecord_
    movsx ebx, dx
    inc edx
    mov byte ptr [esi + ebx], al
record_at_01d5:
    cmp dx, cx
    jl record_at_01c9
    movsx eax, word ptr [_record_mode]
    jmp record_at_020b
record_at_01e3:
    cmp eax, 1
    jne record_at_020b
    xor edx, edx
    jmp record_at_01fd
record_at_01ec:
    movsx eax, dx
    mov al, byte ptr [esi + eax]
    {noimm8s} and eax, 0xff
    call PutRecord_
    inc edx
record_at_01fd:
    cmp dx, cx
    jl record_at_01ec
    {noimm8s} mov eax, 1
    pop esi
    pop ecx
    pop ebx
    ret
record_at_020b:
    cmp eax, 3
    setne al
    xor ah, ah
    pop esi
    pop ecx
    pop ebx
    ret
CloseRecord_:
    push ebx
    push ecx
    push edx
    mov ax, word ptr [_record_mode]
    {noimm8s} cmp ax, 1
    jb record_at_026a
    jbe record_at_023a
    {noimm8s} cmp ax, 3
    ja record_at_026a
    {noimm8s} mov eax, 1
    call savegame_
    jmp record_at_026a
record_at_023a:
    xor eax, eax
    call savegame_
    mov edx, dword ptr [_record_index]
    test edx, edx
    je record_at_026a
    {noimm8s} mov ebx, 1
    {noimm8s} mov eax, OFFSET FLAT:_record_buffer
    mov ecx, dword ptr [_record_file]
    call fwrite_
    test eax, eax
    jne record_at_026a
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
record_at_026a:
    mov eax, dword ptr [_record_file]
    call fclose_
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
