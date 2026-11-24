# Reconstructed __stos module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__STOSB:
    or ecx, ecx
    je __stos_at_0030
    cmp byte ptr [eax], dl
__stos_at_0006:
    test al, 3
    je __stos_at_0013
    mov byte ptr [eax], dl
    inc eax
    ror edx, 8
    dec ecx
    jne __stos_at_0006
__stos_at_0013:
    push ecx
    shr ecx, 2
    call __STOSD
    pop ecx
    and ecx, 3
    je __stos_at_0030
    mov byte ptr [eax], dl
    dec ecx
    je __stos_at_0030
    mov byte ptr [eax + 1], dh
    dec ecx
    je __stos_at_0030
    mov byte ptr [eax + 2], dl
__stos_at_0030:
    ret
    nop
    nop
    nop
    nop
    nop
    nop
__STOSD:
    or ecx, ecx
    je __stos_at_00a2
__stos_at_003b:
    test al, 0x1f
    je __stos_at_0047
    mov dword ptr [eax], edx
    lea eax, [eax + 4]
    dec ecx
    jne __stos_at_003b
__stos_at_0047:
    push ecx
    shr ecx, 2
    je __stos_at_0087
    dec ecx
    je __stos_at_0079
__stos_at_0050:
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], edx
    dec ecx
    mov dword ptr [eax + 8], edx
    mov dword ptr [eax + 0xc], edx
    je __stos_at_0076
    cmp byte ptr [eax + 0x20], dl
    mov dword ptr [eax + 0x10], edx
    mov dword ptr [eax + 0x14], edx
    dec ecx
    mov dword ptr [eax + 0x18], edx
    mov dword ptr [eax + 0x1c], edx
    lea eax, [eax + 0x20]
    jne __stos_at_0050
    lea eax, [eax - 0x10]
__stos_at_0076:
    lea eax, [eax + 0x10]
__stos_at_0079:
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], edx
    mov dword ptr [eax + 8], edx
    mov dword ptr [eax + 0xc], edx
    lea eax, [eax + 0x10]
__stos_at_0087:
    pop ecx
    and ecx, 3
    je __stos_at_00a2
    mov dword ptr [eax], edx
    lea eax, [eax + 4]
    dec ecx
    je __stos_at_00a2
    mov dword ptr [eax], edx
    lea eax, [eax + 4]
    dec ecx
    je __stos_at_00a2
    mov dword ptr [eax], edx
    lea eax, [eax + 4]
__stos_at_00a2:
    ret
ps_module_end:
