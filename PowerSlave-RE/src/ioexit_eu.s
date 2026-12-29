# Reconstructed ioexit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__full_io_exit_:
    xor eax, eax
    call docloseall_
    {disp32} jmp __purgefp_
fcloseall_:
    {noimm8s} mov eax, 5
docloseall_:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, eax
    shl eax, 2
    sub eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov esi, OFFSET FLAT:___iob
    add eax, eax
    xor ebx, ebx
    add esi, eax
    mov eax, dword ptr [___OpenStreams]
    jmp ioexit_at_005e
ioexit_at_0033:
    mov ecx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    {noimm8s} mov edx, 1
    test byte ptr [eax + 0xd], 0x40
    jne ioexit_at_0056
    test byte ptr [eax + 0xd], 8
    jne ioexit_at_0056
    cmp eax, esi
    jb ioexit_at_005c
    {noimm8s} cmp eax, OFFSET FLAT:___iob + 130
    jae ioexit_at_0056
    xor edx, edx
ioexit_at_0056:
    call __shutdown_stream_
    inc ebx
ioexit_at_005c:
    mov eax, ecx
ioexit_at_005e:
    test eax, eax
    jne ioexit_at_0033
    mov eax, ebx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
