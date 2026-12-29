# Reconstructed random.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
GetRandomNumberSeed_:
    push ebx
    push edx
    sub esp, 4
    mov eax, esp
    call _dos_gettime_
    xor edx, edx
    xor eax, eax
    mov dl, byte ptr [esp + 1]
    mov al, byte ptr [esp + 2]
    imul eax, edx
    xor edx, edx
    mov dl, byte ptr [esp + 3]
    imul edx, eax
    {noimm8s} mov ebx, 0x800
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    add esp, 4
    pop edx
    pop ebx
    ret
InitializeRandomNumberGenerator_:
    push ebx
    push edx
    sub esp, 8
    mov eax, esp
    call _dos_gettime_
    xor edx, edx
    xor eax, eax
    mov dl, byte ptr [esp + 2]
    mov al, byte ptr [esp + 1]
    imul eax, edx
    xor edx, edx
    mov dl, byte ptr [esp + 3]
    imul edx, eax
    {noimm8s} mov ebx, 0x800
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    lea eax, [esp + 4]
    mov dword ptr [_rndindex], edx
    call _dos_gettime_
    xor edx, edx
    xor eax, eax
    mov dl, byte ptr [esp + 5]
    mov al, byte ptr [esp + 6]
    imul eax, edx
    xor edx, edx
    mov dl, byte ptr [esp + 7]
    imul edx, eax
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [_sndindex], edx
    add esp, 8
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
SetRandomNumberIndex_:
    mov dword ptr [_rndindex], eax
    ret
    {load} mov eax, eax
GetRandomNumberIndex_:
    mov eax, dword ptr [_rndindex]
    ret
    {load} mov eax, eax
GameRandom_:
    mov eax, dword ptr [_rndindex]
    inc eax
    {noimm8s} and eax, 0x7ff
    mov dword ptr [_rndindex], eax
    mov al, byte ptr [eax + _RandomTable]
    ret
    nop
Random_:
    mov eax, dword ptr [_sndindex]
    inc eax
    {noimm8s} and eax, 0x7ff
    mov dword ptr [_sndindex], eax
    mov al, byte ptr [eax + _RandomTable]
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
