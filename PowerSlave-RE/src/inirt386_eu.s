# Reconstructed inirt386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__InitRtns:
    push esi
    push edi
    push ebx
    push edx
    push es
    mov edx, eax
inirt386_at_0007:
    # Retain the original explicit DS override, including on register-only operations.
    ds
    {noimm8s} mov esi, OFFSET FLAT:__end_TI
    # Retain the original explicit DS override, including on register-only operations.
    ds
    {noimm8s} mov edi, OFFSET FLAT:___anon42 + 6
    mov ebx, edi
    mov al, dl
inirt386_at_0017:
    cmp esi, edi
    jae inirt386_at_002f
    cmp byte ptr [esi], 2
    je inirt386_at_002a
    cmp byte ptr [esi + 1], al
    ja inirt386_at_002a
    mov ebx, esi
    mov al, byte ptr [esi + 1]
inirt386_at_002a:
    add esi, 6
    jmp inirt386_at_0017
inirt386_at_002f:
    cmp ebx, edi
    je inirt386_at_0045
    mov eax, dword ptr [ebx + 2]
    or eax, eax
    je inirt386_at_0040
    push ds
    pop es
    push edx
    call eax
    pop edx
inirt386_at_0040:
    mov byte ptr [ebx], 2
    jmp inirt386_at_0007
inirt386_at_0045:
    pop es
    pop edx
    pop ebx
    pop edi
    pop esi
    ret
__FiniRtns:
    push esi
    push edi
    push ebx
    push es
    mov dh, dl
    mov dl, al
inirt386_at_0053:
    # Retain the original explicit DS override, including on register-only operations.
    ds
    {noimm8s} mov esi, OFFSET FLAT:___anon42 + 6
    # Retain the original explicit DS override, including on register-only operations.
    ds
    {noimm8s} mov edi, OFFSET FLAT:___anon42 + 18
    mov ebx, edi
    mov al, dl
inirt386_at_0063:
    cmp esi, edi
    jae inirt386_at_007b
    cmp byte ptr [esi], 2
    je inirt386_at_0076
    cmp al, byte ptr [esi + 1]
    ja inirt386_at_0076
    mov ebx, esi
    mov al, byte ptr [esi + 1]
inirt386_at_0076:
    add esi, 6
    jmp inirt386_at_0063
inirt386_at_007b:
    cmp ebx, edi
    je inirt386_at_0095
    cmp al, dh
    ja inirt386_at_0090
    mov eax, dword ptr [ebx + 2]
    or eax, eax
    je inirt386_at_0090
    push ds
    pop es
    push edx
    call eax
    pop edx
inirt386_at_0090:
    mov byte ptr [ebx], 2
    jmp inirt386_at_0053
inirt386_at_0095:
    pop es
    pop ebx
    pop edi
    pop esi
    ret
ps_module_end:
