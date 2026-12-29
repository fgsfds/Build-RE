# Reconstructed iomode module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__IOMode_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    cmp eax, dword ptr [___NFiles]
    jb iomode_at_0013
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
iomode_at_0013:
    cmp eax, 5
    jg iomode_at_0049
    mov ebx, eax
    mov eax, dword ptr [__iomode]
    shl ebx, 2
    add eax, ebx
    mov cl, byte ptr [eax + 1]
    test cl, 0x40
    jne iomode_at_0049
    mov ch, cl
    or ch, 0x40
    mov byte ptr [eax + 1], ch
    mov eax, edx
    call isatty_
    test eax, eax
    je iomode_at_0049
    mov eax, dword ptr [__iomode]
    or byte ptr [ebx + eax + 1], 0x20
iomode_at_0049:
    mov eax, dword ptr [__iomode]
    mov eax, dword ptr [eax + edx*4]
    pop edx
    pop ecx
    pop ebx
    ret
__SetIOMode_:
    push ebx
    or dh, 0x40
    mov ebx, edx
    mov edx, eax
    mov eax, dword ptr [__iomode]
    shl edx, 2
    mov dword ptr [edx + eax], ebx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
