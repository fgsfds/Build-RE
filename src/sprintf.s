# Reconstructed sprintf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
mem_putc_:
    push ebx
    push ecx
    mov bl, dl
    mov edx, dword ptr [eax]
    lea ecx, [edx + 1]
    mov dword ptr [eax], ecx
    mov byte ptr [edx], bl
    inc dword ptr [eax + 0x10]
    pop ecx
    pop ebx
    ret
sprintf_:
    push ebx
    push ecx
    push edx
    sub esp, 4
    lea eax, [esp + 0x1c]
    mov edx, dword ptr [esp + 0x18]
    mov ebx, esp
    {noimm8s} mov ecx, OFFSET FLAT:mem_putc_
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x14]
    call __prtf_
    mov edx, dword ptr [esp + 0x14]
    mov byte ptr [edx + eax], 0
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
