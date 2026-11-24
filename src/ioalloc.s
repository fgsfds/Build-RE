# Reconstructed ioalloc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__ioalloc_:
    push ecx
    push edx
    mov edx, eax
    call __chktty_
    cmp dword ptr [edx + 0x14], 0
    jne ioalloc_at_0035
    mov ah, byte ptr [edx + 0xd]
    test ah, 2
    je ioalloc_at_0020
    {noimm8s} mov dword ptr [edx + 0x14], 0x86
    jmp ioalloc_at_0035
ioalloc_at_0020:
    test ah, 4
    je ioalloc_at_002e
    {noimm8s} mov dword ptr [edx + 0x14], 1
    jmp ioalloc_at_0035
ioalloc_at_002e:
    {noimm8s} mov dword ptr [edx + 0x14], 0x1000
ioalloc_at_0035:
    mov eax, dword ptr [edx + 0x14]
    call _nmalloc_
    mov dword ptr [edx + 8], eax
    test eax, eax
    jne ioalloc_at_0064
    lea eax, [edx + 0x18]
    mov cl, byte ptr [edx + 0xd]
    {noimm8s} mov dword ptr [edx + 0x14], 1
    and cl, 0xf8
    mov dword ptr [edx + 8], eax
    mov ch, cl
    mov byte ptr [edx + 0xd], cl
    or ch, 4
    mov byte ptr [edx + 0xd], ch
    jmp ioalloc_at_0068
ioalloc_at_0064:
    or byte ptr [edx + 0xc], 8
ioalloc_at_0068:
    mov eax, dword ptr [edx + 8]
    {noimm8s} mov dword ptr [edx + 4], 0
    mov dword ptr [edx], eax
    pop edx
    pop ecx
    ret
ps_module_end:
