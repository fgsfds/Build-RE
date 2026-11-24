# Reconstructed intd386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
intdos_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, edx
    mov edi, eax
    push ebp
    push edx
    mov eax, dword ptr [edi]
    mov ebx, dword ptr [edi + 4]
    mov ecx, dword ptr [edi + 8]
    mov edx, dword ptr [edi + 0xc]
    mov esi, dword ptr [edi + 0x10]
    mov edi, dword ptr [edi + 0x14]
    clc
    int 0x21
    mov ebp, edi
    pop edi
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [edi + 0xc], edx
    mov dword ptr [edi + 0x10], esi
    mov dword ptr [edi + 0x14], ebp
    sbb eax, eax
    pop ebp
    mov edx, eax
    {disp8} mov ebx, dword ptr [ebp]
    mov dword ptr [ebp + 0x18], eax
    mov eax, ebx
    call _dosretax_
    {disp8} mov eax, dword ptr [ebp]
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
