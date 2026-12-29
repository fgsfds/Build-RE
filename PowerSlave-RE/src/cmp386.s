# Reconstructed cmp386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strcmp_:
    push ebx
    push ecx
    mov ebx, eax
    cmp eax, edx
    je cmp386_at_0074
cmp386_at_0008:
    mov eax, dword ptr [ebx]
    mov ecx, dword ptr [edx]
    cmp ecx, eax
    jne cmp386_at_0079
    not ecx
    {noimm8s} add eax, 0xfefefeff
    and eax, ecx
    {noimm8s} and eax, 0x80808080
    jne cmp386_at_0074
    mov eax, dword ptr [ebx + 4]
    mov ecx, dword ptr [edx + 4]
    cmp ecx, eax
    jne cmp386_at_0079
    not ecx
    {noimm8s} add eax, 0xfefefeff
    and eax, ecx
    {noimm8s} and eax, 0x80808080
    jne cmp386_at_0074
    mov eax, dword ptr [ebx + 8]
    mov ecx, dword ptr [edx + 8]
    cmp ecx, eax
    jne cmp386_at_0079
    not ecx
    {noimm8s} add eax, 0xfefefeff
    and eax, ecx
    {noimm8s} and eax, 0x80808080
    jne cmp386_at_0074
    mov eax, dword ptr [ebx + 0xc]
    mov ecx, dword ptr [edx + 0xc]
    cmp ecx, eax
    jne cmp386_at_0079
    add ebx, 0x10
    add edx, 0x10
    not ecx
    {noimm8s} add eax, 0xfefefeff
    and eax, ecx
    {noimm8s} and eax, 0x80808080
    je cmp386_at_0008
cmp386_at_0074:
    sub eax, eax
    pop ecx
    pop ebx
    ret
cmp386_at_0079:
    cmp al, cl
    jne cmp386_at_009a
    cmp al, 0
    je cmp386_at_0074
    cmp ah, ch
    jne cmp386_at_009a
    cmp ah, 0
    je cmp386_at_0074
    shr eax, 0x10
    shr ecx, 0x10
    cmp al, cl
    jne cmp386_at_009a
    cmp al, 0
    je cmp386_at_0074
    cmp ah, ch
cmp386_at_009a:
    sbb eax, eax
    or al, 1
    pop ecx
    pop ebx
    ret
ps_module_end:
