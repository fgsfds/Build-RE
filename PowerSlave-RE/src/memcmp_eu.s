# Reconstructed memcmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
memcmp_:
    push ecx
    push esi
    push edi
    mov ecx, ebx
    mov edi, edx
    mov esi, eax
    push es
    mov eax, ds
    mov es, eax
    xor eax, eax
    repe cmpsb byte ptr [esi], byte ptr es:[edi]
    je memcmp_at_0019
    sbb eax, eax
    sbb eax, -1
memcmp_at_0019:
    pop es
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
