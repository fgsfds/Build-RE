; Shared early-return jump and selector-based block release with adjacent coalescing.
free_early_return:
    jmp near ptr free_done
__MemFree:
    push esi
    push edi
    push ecx
    push ds
    mov ds, dx
    db 0bh, 0c0h ; or eax, eax (original register encoding)
    je short free_early_return
    db 08bh, 0f0h ; mov esi, eax (original register encoding)
    sub esi, 4
    mov eax, dword ptr [esi]
    test al, 1
    je short free_early_return
    and al, 0feh
    db 08bh, 0feh ; mov edi, esi (original register encoding)
    db 03h, 0f8h ; add edi, eax (original register encoding)
    test dword ptr [edi], 1
    jne short free_find_insertion
    cmp edi, dword ptr [ebx + 8]
    jne short free_merge_next
    mov dword ptr [ebx + 8], esi
free_merge_next:
    add eax, dword ptr [edi]
    mov dword ptr [esi], eax
    push ebx
    mov ebx, dword ptr [edi + 4]
    mov edi, dword ptr [edi + 8]
    mov dword ptr [ebx + 8], edi
    mov dword ptr [edi + 4], ebx
    pop ebx
    dec dword ptr [ebx + 018h]
    jmp short free_merge_previous
free_find_insertion:
    mov dword ptr [esi], eax
    mov edi, dword ptr [ebx + 8]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jae short free_search_after_cursor
    cmp esi, dword ptr [edi + 4]
    ja short free_merge_previous
    mov edi, dword ptr [ebx + 024h]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jb short free_merge_previous
    jmp short free_choose_search_path
free_search_after_cursor:
    mov edi, dword ptr [edi + 8]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jb short free_merge_previous
    lea edi, [ebx + 01ch]
    cmp esi, dword ptr [ebx + 020h]
    ja short free_merge_previous
free_choose_search_path:
    db 02bh, 0d2h ; sub edx, edx (original register encoding)
    mov eax, dword ptr [ebx + 014h]
    mov ecx, dword ptr [ebx + 018h]
    inc ecx
    div ecx
    dec ecx
    db 03bh, 0c1h ; cmp eax, ecx (original register encoding)
    jae short free_scan_free_blocks
    mov edx, dword ptr [ebx + 014h]
    db 02bh, 0d1h ; sub edx, ecx (original register encoding)
    db 03h, 0c0h ; add eax, eax (original register encoding)
    db 03bh, 0d1h ; cmp edx, ecx (original register encoding)
    ja short free_scan_physical_blocks
    db 02bh, 0c0h ; sub eax, eax (original register encoding)
free_scan_physical_blocks:
    db 08bh, 0feh ; mov edi, esi (original register encoding)
    add edi, dword ptr [esi]
free_next_physical_block:
    mov edx, dword ptr [edi]
    test dl, 1
    je short free_merge_previous
    cmp edx, -1
    je short free_scan_free_blocks
    and dl, 0feh
    db 03h, 0fah ; add edi, edx (original register encoding)
    dec eax
    jne short free_next_physical_block
free_scan_free_blocks:
    mov edi, dword ptr [ebx + 8]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jae short free_next_free_block
    mov edi, dword ptr [ebx + 024h]
free_next_free_block:
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jb short free_merge_previous
    mov edi, dword ptr [edi + 8]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jb short free_merge_previous
    mov edi, dword ptr [edi + 8]
    db 03bh, 0f7h ; cmp esi, edi (original register encoding)
    jb short free_merge_previous
    mov edi, dword ptr [edi + 8]
    jmp short free_next_free_block
free_merge_previous:
    mov edx, dword ptr [edi + 4]
    mov ecx, dword ptr [esi]
    db 087h, 0d7h ; xchg edi, edx (original register encoding)
    db 08bh, 0c7h ; mov eax, edi (original register encoding)
    add eax, dword ptr [edi]
    db 03bh, 0c6h ; cmp eax, esi (original register encoding)
    jne short free_insert_free_block
    add ecx, dword ptr [edi]
    mov dword ptr [edi], ecx
    cmp esi, dword ptr [ebx + 8]
    jne short free_use_merged_block
    mov dword ptr [ebx + 8], edi
free_use_merged_block:
    db 08bh, 0f7h ; mov esi, edi (original register encoding)
    jmp short free_update_counts
free_insert_free_block:
    inc dword ptr [ebx + 018h]
    mov dword ptr [esi + 8], edx
    mov dword ptr [esi + 4], edi
    mov dword ptr [edi + 8], esi
    db 08bh, 0fah ; mov edi, edx (original register encoding)
    mov dword ptr [edi + 4], esi
free_update_counts:
    dec dword ptr [ebx + 014h]
    cmp esi, dword ptr [ebx + 8]
    jae short free_update_largest
    cmp ecx, dword ptr [ebx + 0ch]
    jbe short free_update_largest
    mov dword ptr [ebx + 0ch], ecx
free_update_largest:
    cmp ecx, dword ptr [ebx + 010h]
    jbe short free_done
    mov dword ptr [ebx + 010h], ecx
free_done:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret
