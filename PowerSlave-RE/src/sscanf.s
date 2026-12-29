# Reconstructed sscanf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
cget_string_:
    push ebx
    push edx
    mov ebx, dword ptr [eax + 8]
    xor edx, edx
    mov dl, byte ptr [ebx]
    test edx, edx
    je sscanf_at_0016
    inc ebx
    mov dword ptr [eax + 8], ebx
    mov eax, edx
    pop edx
    pop ebx
    ret
sscanf_at_0016:
    mov bl, byte ptr [eax + 0x10]
    or bl, 2
    {noimm8s} mov edx, 0xffffffff
    mov byte ptr [eax + 0x10], bl
    mov eax, edx
    pop edx
    pop ebx
    ret
uncget_string_:
    dec dword ptr [edx + 8]
    ret
vsscanf_:
    push ecx
    push esi
    sub esp, 0x14
    {noimm8s} mov ecx, OFFSET FLAT:cget_string_
    {noimm8s} mov esi, OFFSET FLAT:uncget_string_
    mov dword ptr [esp + 8], eax
    mov eax, esp
    mov dword ptr [esp], ecx
    mov dword ptr [esp + 4], esi
    call __scnf_
    add esp, 0x14
    pop esi
    pop ecx
    ret
sscanf_:
    push ebx
    push edx
    sub esp, 4
    lea ebx, [esp + 0x18]
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x14]
    mov dword ptr [esp], ebx
    mov ebx, esp
    call vsscanf_
    add esp, 4
    pop edx
    pop ebx
    ret
ps_module_end:
