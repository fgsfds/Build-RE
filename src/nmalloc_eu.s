# Reconstructed nmalloc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_nmalloc_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push es
    push fs
    push gs
    push ebp
    sub esp, 4
    mov esi, eax
    test eax, eax
    je nmalloc_at_0019
    cmp eax, -0x2c
    jbe nmalloc_at_0020
nmalloc_at_0019:
    xor eax, eax
    {disp32} jmp nmalloc_at_00d4
nmalloc_at_0020:
    {noimm8s} mov ebp, OFFSET FLAT:___nheapbeg
    lea edi, [esi + 3]
    xor ah, ah
    xor edx, edx
    mov byte ptr [esp], ah
    and di, 0xfffc
nmalloc_at_0033:
    mov eax, edi
    cmp edi, 0xc
    jae nmalloc_at_003f
    {noimm8s} mov eax, 0xc
nmalloc_at_003f:
    cmp eax, dword ptr [___LargestSizeB4MiniHeapRover]
    jbe nmalloc_at_005f
    mov ecx, dword ptr [___MiniHeapRover]
    test ecx, ecx
    jne nmalloc_at_0097
nmalloc_at_0051:
    mov dword ptr [___LargestSizeB4MiniHeapRover], ecx
    mov ecx, dword ptr [___nheapbeg]
    jmp nmalloc_at_0097
nmalloc_at_005f:
    xor ecx, ecx
    jmp nmalloc_at_0051
nmalloc_at_0063:
    mov edx, ds
    mov eax, ebp
    mov dword ptr [___MiniHeapRover], ecx
    {noimm8s} and edx, 0xffff
    mov ebx, ecx
    mov eax, esi
    call __MemAllocator
    mov edx, eax
    test eax, eax
    jne nmalloc_at_00ca
    mov ebx, dword ptr [___LargestSizeB4MiniHeapRover]
    mov eax, dword ptr [ecx + 0x14]
    cmp eax, ebx
    jbe nmalloc_at_0094
    mov dword ptr [___LargestSizeB4MiniHeapRover], eax
nmalloc_at_0094:
    mov ecx, dword ptr [ecx + 8]
nmalloc_at_0097:
    test ecx, ecx
    jne nmalloc_at_0063
    cmp byte ptr [esp], 0
    jne nmalloc_at_00ac
    mov eax, esi
    call __ExpandDGROUP_
    test eax, eax
    jne nmalloc_at_00c1
nmalloc_at_00ac:
    mov eax, esi
    call __nmemneed_
    test eax, eax
    je nmalloc_at_00ca
    xor cl, cl
    mov byte ptr [esp], cl
    {disp32} jmp nmalloc_at_0033
nmalloc_at_00c1:
    mov byte ptr [esp], 1
    {disp32} jmp nmalloc_at_0033
nmalloc_at_00ca:
    xor ch, ch
    mov eax, edx
    mov byte ptr [___nheap_clean], ch
nmalloc_at_00d4:
    add esp, 4
    pop ebp
    pop gs
    pop fs
    pop es
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
