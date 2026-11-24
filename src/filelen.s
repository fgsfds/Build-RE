# Reconstructed filelen module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
filelength_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    {noimm8s} mov ebx, 1
    xor edx, edx
    call _lseek_
    mov esi, eax
    cmp eax, -1
    je filelen_at_0037
    {noimm8s} mov ebx, 2
    mov eax, ecx
    xor edx, edx
    call _lseek_
    mov edi, eax
    mov edx, esi
    xor ebx, ebx
    mov eax, ecx
    call _lseek_
    mov eax, edi
filelen_at_0037:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
