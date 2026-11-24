# Reconstructed ftell module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
ftell_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    mov eax, dword ptr [eax + 0x10]
    call tell_
    mov ebx, eax
    cmp eax, -1
    je ftell_at_002c
    mov ecx, dword ptr [edx + 4]
    test ecx, ecx
    je ftell_at_002a
    test byte ptr [edx + 0xd], 0x10
    je ftell_at_0026
    lea ebx, [ecx + eax]
    jmp ftell_at_002a
ftell_at_0026:
    mov ebx, eax
    sub ebx, ecx
ftell_at_002a:
    mov eax, ebx
ftell_at_002c:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
