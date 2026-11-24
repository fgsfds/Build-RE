# Reconstructed vsprintf module; preserves original register and stack calling sequences.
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
vsprintf_:
    push ecx
    push esi
    mov esi, eax
    {noimm8s} mov ecx, OFFSET FLAT:mem_putc_
    call __prtf_
    mov byte ptr [esi + eax], 0
    pop esi
    pop ecx
    ret
ps_module_end:
