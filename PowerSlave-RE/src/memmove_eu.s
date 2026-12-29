# Reconstructed memmove module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
memmove_:
    push ecx
    push esi
    push edi
    mov ecx, ebx
    cmp edx, eax
    je memmove_at_0049
    jae memmove_at_0033
    lea edi, [edx + ebx]
    cmp edi, eax
    jbe memmove_at_0033
    lea esi, [edi - 1]
    lea edi, [eax + ebx]
    mov edx, ds
    dec edi
    push es
    mov es, edx
    std
    dec esi
    dec edi
    shr ecx, 1
    rep movsw word ptr es:[edi], word ptr [esi]
    adc ecx, ecx
    inc esi
    inc edi
    # Retain the original redundant operand-size prefix on a byte string operation.
    data16
    rep movsb byte ptr es:[edi], byte ptr [esi]
    pop es
    cld
    pop edi
    pop esi
    pop ecx
    ret
memmove_at_0033:
    mov esi, edx
    mov edi, eax
    mov edx, ds
    push es
    mov es, edx
    push ecx
    shr ecx, 2
    rep movsd dword ptr es:[edi], dword ptr [esi]
    pop ecx
    and ecx, 3
    rep movsb byte ptr es:[edi], byte ptr [esi]
    pop es
memmove_at_0049:
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
