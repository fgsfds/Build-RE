# Reconstructed intx386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
int386x_:
    push esi
    push edi
    push ebp
    mov ebp, ebx
    mov ebx, ecx
    mov esi, eax
    mov edi, edx
    mov edx, ebp
    call __int386x_
    {disp8} mov eax, dword ptr [ebp]
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
