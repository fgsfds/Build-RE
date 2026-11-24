# Reconstructed chk8087 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__save_8087_:
    wait
    fnsave [eax]
    wait
    ret
__rest_8087_:
    frstor [eax]
    wait
    ret
__init_8087_:
    push ebx
    push edx
    cmp byte ptr [__real87], 0
    je chk8087_at_002a
    {noimm8s} mov edx, OFFSET FLAT:__save_8087_
    {noimm8s} mov ebx, OFFSET FLAT:__rest_8087_
    mov dword ptr [___Save8087], edx
    mov dword ptr [___Rest8087], ebx
chk8087_at_002a:
    xor eax, eax
    mov ax, word ptr [__8087cw]
    call __init_80x87
    pop edx
    pop ebx
    ret
_fpreset_:
    cmp byte ptr [__real87], 0
    jne __init_8087_
    ret
__chk8087_:
    push edx
    mov ah, byte ptr [__8087]
    test ah, ah
    jne chk8087_at_0088
    mov byte ptr [__real87], ah
    {load} sub eax, eax
    push eax
    fninit
    fnstcw word ptr [esp]
    pop eax
    {load} mov al, ah
    xor dl, dl
    {noimm8s} and eax, 0xff
    cmp eax, 3
    jne chk8087_at_0073
    call __init_8087_
    mov dl, al
chk8087_at_0073:
    cmp byte ptr [__no87], 0
    jne chk8087_at_0088
    mov byte ptr [__8087], dl
    mov byte ptr [__real87], dl
chk8087_at_0088:
    pop edx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
