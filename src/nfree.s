# Reconstructed nfree module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_nfree_:
    push ebx
    push ecx
    push edx
    push ebp
    mov ebx, eax
    mov ecx, dword ptr [___nheapbeg]
    jmp nfree_at_0019
nfree_at_000e:
    cmp ecx, ebx
    ja nfree_at_0016
    cmp ebx, edx
    jb nfree_at_0020
nfree_at_0016:
    mov ecx, dword ptr [ecx + 8]
nfree_at_0019:
    mov edx, dword ptr [ecx + 8]
    test edx, edx
    jne nfree_at_000e
nfree_at_0020:
    {noimm8s} mov eax, OFFSET FLAT:___nheapbeg
    mov edx, ds
    {noimm8s} and edx, 0xffff
    mov eax, ebx
    mov ebx, ecx
    call __MemFree
    cmp ecx, dword ptr [___MiniHeapRover]
    je nfree_at_0051
    mov ebp, dword ptr [___LargestSizeB4MiniHeapRover]
    mov edx, dword ptr [ecx + 0x14]
    cmp edx, ebp
    jbe nfree_at_0051
    mov dword ptr [___LargestSizeB4MiniHeapRover], edx
nfree_at_0051:
    xor ah, ah
    mov byte ptr [___nheap_clean], ah
    pop ebp
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
