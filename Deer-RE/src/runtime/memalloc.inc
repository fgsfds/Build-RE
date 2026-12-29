; Adapted from Fate-RE 59df3ddd, src/runtime/memalloc.inc.
; Allocate and coalesce blocks in a Watcom near-heap free list.
; The new block follows its four-byte size tag. Bit zero marks it busy.
MIN_BLOCK equ 12
FREE_HEAD equ 32
HEAD_PREV equ 36
HEAD_NEXT equ 40
FREE_COUNT equ 28
USED_COUNT equ 24
LARGEST equ 20
BEFORE_ROVER equ 16
ROVER equ 12

; EAX is the request size, DX selects the heap and EBX is its header.
; Round up the allocation and keep enough space for both free links.
__MemAllocator:
    push esi
    push edi
    push ecx
    push ds
    mov ds, dx
    or eax, eax
    je short return_null
    add eax, 7
    jb short return_null
    and al, 0fch
    mov edx, MIN_BLOCK
    sub eax, edx
    cmc
    sbb ecx, ecx
    and eax, ecx
    add eax, edx
    cmp eax, dword ptr [ebx + LARGEST]
    ja short return_null
    mov esi, dword ptr [ebx + ROVER]
    mov edi, dword ptr [ebx + BEFORE_ROVER]
    cmp eax, edi
    ja short check_free_block
    mov esi, dword ptr [ebx + HEAD_NEXT]
    sub edi, edi

; EDI tracks the largest rejected block before the next rover.
check_free_block:
    mov edx, dword ptr [esi]
    cmp eax, edx
    jbe short allocate_block
    sub edi, edx
    cmc
    sbb ecx, ecx
    and edi, ecx
    add edi, edx
    lea edx, [ebx + FREE_HEAD]
    mov esi, dword ptr [esi + 8]
    cmp esi, edx
    jne short check_free_block
    mov dword ptr [ebx + LARGEST], edi

return_null:
    sub eax, eax
    jmp short restore_registers

allocate_block:
    sub edx, eax
    mov dword ptr [ebx + BEFORE_ROVER], edi
    inc dword ptr [ebx + USED_COUNT]
    mov ecx, dword ptr [esi + 8]
    cmp edx, MIN_BLOCK
    jb short unlink_whole_block
    mov edi, esi
    add edi, eax
    mov dword ptr [ebx + ROVER], edi
    mov dword ptr [edi], edx
    mov dword ptr [esi], eax
    mov ebx, dword ptr [esi + 4]
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [ebx + 8], edi
    mov ebx, ecx
    mov dword ptr [ebx + 4], edi
    jmp short mark_allocated

unlink_whole_block:
    dec dword ptr [ebx + FREE_COUNT]
    mov eax, esi
    mov edi, ecx
    mov esi, dword ptr [esi + 4]
    mov dword ptr [esi + 8], edi
    mov dword ptr [edi + 4], esi
    mov dword ptr [ebx + ROVER], esi
    mov esi, eax

mark_allocated:
    or dword ptr [esi], 1
    mov eax, esi
    add eax, 4

restore_registers:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret

; The two early exits in __MemFree share this jump back to the epilogue.
memfree_return_thunk:
    jmp near ptr memfree_shared_return

__MemFree:
    push esi
    push edi
    push ecx
    push ds
    mov ds, dx
    or eax, eax
    je short memfree_return_thunk
    mov esi, eax
    sub esi, 4
    mov eax, dword ptr [esi]
    test al, 1
    je short memfree_return_thunk
    and al, 0feh
    mov edi, esi
    add edi, eax
    test dword ptr [edi], 1
    jne short find_insertion_point
    cmp edi, dword ptr [ebx + ROVER]
    jne short merge_next_block
    mov dword ptr [ebx + ROVER], esi

merge_next_block:
    add eax, dword ptr [edi]
    mov dword ptr [esi], eax
    push ebx
    mov ebx, dword ptr [edi + 4]
    mov edi, dword ptr [edi + 8]
    mov dword ptr [ebx + 8], edi
    mov dword ptr [edi + 4], ebx
    pop ebx
    dec dword ptr [ebx + FREE_COUNT]
    jmp short check_previous_block

find_insertion_point:
    mov dword ptr [esi], eax
    mov edi, dword ptr [ebx + ROVER]
    cmp esi, edi
    jae short check_next_free_block
    cmp esi, dword ptr [edi + 4]
    ja short check_previous_block
    mov edi, dword ptr [ebx + HEAD_NEXT]
    cmp esi, edi
    jb short check_previous_block
    jmp short estimate_scan_cost

check_next_free_block:
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb short check_previous_block
    lea edi, [ebx + FREE_HEAD]
    cmp esi, dword ptr [ebx + HEAD_PREV]
    ja short check_previous_block

; Decide whether to walk the free list or inspect consecutive blocks.
estimate_scan_cost:
    sub edx, edx
    mov eax, dword ptr [ebx + USED_COUNT]
    mov ecx, dword ptr [ebx + FREE_COUNT]
    inc ecx
    div ecx
    dec ecx
    cmp eax, ecx
    jae short scan_free_list
    mov edx, dword ptr [ebx + USED_COUNT]
    sub edx, ecx
    add eax, eax
    cmp edx, ecx
    ja short scan_forward
    sub eax, eax

scan_forward:
    mov edi, esi
    add edi, dword ptr [esi]

inspect_adjacent_block:
    mov edx, dword ptr [edi]
    test dl, 1
    je short check_previous_block
    cmp edx, -1
    je short scan_free_list
    and dl, 0feh
    add edi, edx
    dec eax
    jne short inspect_adjacent_block

scan_free_list:
    mov edi, dword ptr [ebx + ROVER]
    cmp esi, edi
    jae short check_free_list_position
    mov edi, dword ptr [ebx + HEAD_NEXT]

check_free_list_position:
    cmp esi, edi
    jb short check_previous_block
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb short check_previous_block
    mov edi, dword ptr [edi + 8]
    cmp esi, edi
    jb short check_previous_block
    mov edi, dword ptr [edi + 8]
    jmp short check_free_list_position

; Merge with the preceding free block when its end meets this block.
check_previous_block:
    mov edx, dword ptr [edi + 4]
    mov ecx, dword ptr [esi]
    exchange_neighbors
    mov eax, edi
    add eax, dword ptr [edi]
    cmp eax, esi
    jne short insert_free_block
    add ecx, dword ptr [edi]
    mov dword ptr [edi], ecx
    cmp esi, dword ptr [ebx + ROVER]
    jne short use_merged_block
    mov dword ptr [ebx + ROVER], edi

use_merged_block:
    mov esi, edi
    jmp short update_heap_counters

insert_free_block:
    inc dword ptr [ebx + FREE_COUNT]
    mov dword ptr [esi + 8], edx
    mov dword ptr [esi + 4], edi
    mov dword ptr [edi + 8], esi
    mov edi, edx
    mov dword ptr [edi + 4], esi

update_heap_counters:
    dec dword ptr [ebx + USED_COUNT]
    cmp esi, dword ptr [ebx + ROVER]
    jae short check_largest_free_block
    cmp ecx, dword ptr [ebx + BEFORE_ROVER]
    jbe short check_largest_free_block
    mov dword ptr [ebx + BEFORE_ROVER], ecx

check_largest_free_block:
    cmp ecx, dword ptr [ebx + LARGEST]
    jbe short memfree_shared_return
    mov dword ptr [ebx + LARGEST], ecx

memfree_shared_return:
    pop ds
    pop ecx
    pop edi
    pop esi
    ret
