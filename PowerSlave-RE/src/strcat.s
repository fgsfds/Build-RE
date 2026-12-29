# Reconstructed strcat module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strcat_:
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    push es
    push ds
    pop es
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
strcat_at_0013:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    {disp32} je strcat_at_002f
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne strcat_at_0013
strcat_at_002f:
    pop edi
    pop es
    mov eax, edi
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
