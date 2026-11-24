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
    push esi
    push ebp
    mov esi, eax
    test eax, eax
    {disp32} je nfree_at_007c
    mov ecx, dword ptr [___MiniHeapFreeRover]
    test ecx, ecx
    je nfree_at_0022
    cmp ecx, eax
    ja nfree_at_0022
    cmp eax, dword ptr [ecx + 8]
    jb nfree_at_003c
nfree_at_0022:
    mov ecx, dword ptr [___nheapbeg]
    jmp nfree_at_0035
nfree_at_002a:
    cmp ecx, esi
    ja nfree_at_0032
    cmp esi, ebx
    jb nfree_at_003c
nfree_at_0032:
    mov ecx, dword ptr [ecx + 8]
nfree_at_0035:
    mov ebx, dword ptr [ecx + 8]
    test ebx, ebx
    jne nfree_at_002a
nfree_at_003c:
    {noimm8s} mov eax, OFFSET FLAT:___nheapbeg
    mov edx, ds
    {noimm8s} and edx, 0xffff
    mov ebx, ecx
    mov eax, esi
    call __MemFree
    mov ebp, dword ptr [___MiniHeapRover]
    mov dword ptr [___MiniHeapFreeRover], ecx
    cmp ecx, ebp
    jae nfree_at_0074
    mov eax, dword ptr [___LargestSizeB4MiniHeapRover]
    mov edx, dword ptr [ecx + 0x14]
    cmp edx, eax
    jbe nfree_at_0074
    mov dword ptr [___LargestSizeB4MiniHeapRover], edx
nfree_at_0074:
    xor ah, ah
    mov byte ptr [___nheap_clean], ah
nfree_at_007c:
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
