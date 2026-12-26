; Allocate an aligned block from the selector-based free list, splitting or unlinking it.
__MemAllocator:
    push esi
    push edi
    push ecx
    push ds
    mov ds, dx
    db 0bh, 0c0h ; or eax, eax (original register encoding)
    je short alloc_failed
    db 05h, 7, 0, 0, 0 ; add eax, 7 (full-width immediate)
    jb short alloc_failed
    and al, 0fch
    mov edx, 0ch
    db 02bh, 0c2h ; sub eax, edx (original register encoding)
    cmc
    db 01bh, 0c9h ; sbb ecx, ecx (original register encoding)
    db 023h, 0c1h ; and eax, ecx (original register encoding)
    db 03h, 0c2h ; add eax, edx (original register encoding)
    cmp eax, dword ptr [ebx + 010h]
    ja short alloc_failed
    mov esi, dword ptr [ebx + 8]
    mov edi, dword ptr [ebx + 0ch]
    db 03bh, 0c7h ; cmp eax, edi (original register encoding)
    ja short alloc_scan_free_list
    mov esi, dword ptr [ebx + 024h]
    db 02bh, 0ffh ; sub edi, edi (original register encoding)
alloc_scan_free_list:
    mov edx, dword ptr [esi]
    db 03bh, 0c2h ; cmp eax, edx (original register encoding)
    jbe near ptr alloc_allocate_found
    db 02bh, 0fah ; sub edi, edx (original register encoding)
    cmc
    db 01bh, 0c9h ; sbb ecx, ecx (original register encoding)
    db 023h, 0f9h ; and edi, ecx (original register encoding)
    db 03h, 0fah ; add edi, edx (original register encoding)
    lea edx, [ebx + 01ch]
    mov esi, dword ptr [esi + 8]
    db 03bh, 0f2h ; cmp esi, edx (original register encoding)
    jne short alloc_scan_free_list
    mov dword ptr [ebx + 010h], edi
alloc_failed:
    db 02bh, 0c0h ; sub eax, eax (original register encoding)
    jmp short alloc_done
alloc_allocate_found:
    db 02bh, 0d0h ; sub edx, eax (original register encoding)
    mov dword ptr [ebx + 0ch], edi
    inc dword ptr [ebx + 014h]
    mov ecx, dword ptr [esi + 8]
    cmp edx, 0ch
    jb short alloc_unlink_whole_block
    db 08bh, 0feh ; mov edi, esi (original register encoding)
    db 03h, 0f8h ; add edi, eax (original register encoding)
    mov dword ptr [ebx + 8], edi
    mov dword ptr [edi], edx
    mov dword ptr [esi], eax
    mov ebx, dword ptr [esi + 4]
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [ebx + 8], edi
    db 08bh, 0d9h ; mov ebx, ecx (original register encoding)
    mov dword ptr [ebx + 4], edi
    jmp short alloc_mark_allocated
alloc_unlink_whole_block:
    dec dword ptr [ebx + 018h]
    db 08bh, 0c6h ; mov eax, esi (original register encoding)
    db 08bh, 0f9h ; mov edi, ecx (original register encoding)
    mov esi, dword ptr [esi + 4]
    mov dword ptr [esi + 8], edi
    mov dword ptr [edi + 4], esi
    mov dword ptr [ebx + 8], esi
    db 08bh, 0f0h ; mov esi, eax (original register encoding)
alloc_mark_allocated:
    or dword ptr [esi], 1
    db 08bh, 0c6h ; mov eax, esi (original register encoding)
    db 05h, 4, 0, 0, 0 ; add eax, 4 (full-width immediate)
alloc_done:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret
