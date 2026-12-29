# Reconstructed find386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_dos_findfirst_:
    push ecx
    push eax
    push edx
    mov edx, ebx
    mov ah, 0x1a
    int 0x21
    pop ecx
    pop edx
    mov ah, 0x4e
    int 0x21
    call __doserror_
    mov edx, ebx
    call find386_at_003c
    pop ecx
    ret
_dos_findnext_:
    push edx
    mov edx, eax
    mov ah, 0x1a
    int 0x21
    call find386_at_005f
    mov ah, 0x4f
    int 0x21
    call __doserror_
    call find386_at_003c
    pop edx
    ret
_dos_findclose_:
    xor eax, eax
    ret
find386_at_003c:
    cmp byte ptr [__Extender], 9
    jne find386_at_005e
    push eax
    push ebx
    push ecx
    push esi
    push edi
    mov ah, 0x2f
    int 0x21
    mov esi, ebx
    mov edi, edx
    {noimm8s} mov ecx, 0x2b
    rep movsb byte ptr es:[edi], byte ptr [esi]
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop eax
find386_at_005e:
    ret
find386_at_005f:
    cmp byte ptr [__Extender], 9
    jne find386_at_0081
    push eax
    push ebx
    push ecx
    push esi
    push edi
    mov ah, 0x2f
    int 0x21
    mov edi, ebx
    mov esi, edx
    {noimm8s} mov ecx, 0x2b
    rep movsb byte ptr es:[edi], byte ptr [esi]
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop eax
find386_at_0081:
    ret
ps_module_end:
