# Reconstructed setvbuf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
setvbuf_:
    push esi
    mov esi, eax
    {noimm8s} cmp ecx, 0x7fffffff
    jbe setvbuf_at_0012
setvbuf_at_000b:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
setvbuf_at_0012:
    {noimm8s} cmp ebx, 0x200
    jb setvbuf_at_0024
    jbe setvbuf_at_002c
    {noimm8s} cmp ebx, 0x400
    jmp setvbuf_at_002a
setvbuf_at_0024:
    {noimm8s} cmp ebx, 0x100
setvbuf_at_002a:
    jne setvbuf_at_000b
setvbuf_at_002c:
    test edx, edx
    je setvbuf_at_0034
    test ecx, ecx
    je setvbuf_at_000b
setvbuf_at_0034:
    mov eax, esi
    call __chktty_
    test ecx, ecx
    je setvbuf_at_0042
    mov dword ptr [esi + 0x14], ecx
setvbuf_at_0042:
    mov ah, byte ptr [esi + 0xd]
    mov dword ptr [esi + 8], edx
    and ah, 0xf8
    mov byte ptr [esi + 0xd], ah
    mov ecx, dword ptr [esi + 0xc]
    mov dword ptr [esi], edx
    or ecx, ebx
    mov dword ptr [esi + 0xc], ecx
    test edx, edx
    jne setvbuf_at_0063
    mov eax, esi
    call __ioalloc_
setvbuf_at_0063:
    xor eax, eax
    pop esi
    ret
ps_module_end:
