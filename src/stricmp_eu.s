# Reconstructed stricmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_stricmp_:
    push ebx
    push ecx
    mov ebx, eax
stricmp_at_0004:
    mov al, byte ptr [ebx]
    xor ecx, ecx
    mov ah, byte ptr [edx]
    mov cl, al
    cmp ecx, 0x41
    jl stricmp_at_0018
    cmp ecx, 0x5a
    jg stricmp_at_0018
    add al, 0x20
stricmp_at_0018:
    xor ecx, ecx
    mov cl, ah
    cmp ecx, 0x41
    jl stricmp_at_0029
    cmp ecx, 0x5a
    jg stricmp_at_0029
    add ah, 0x20
stricmp_at_0029:
    cmp al, ah
    jne stricmp_at_0035
    test ah, ah
    je stricmp_at_0035
    inc ebx
    inc edx
    jmp stricmp_at_0004
stricmp_at_0035:
    xor edx, edx
    mov dl, al
    mov al, ah
    {noimm8s} and eax, 0xff
    sub edx, eax
    mov eax, edx
    pop ecx
    pop ebx
    ret
ps_module_end:
