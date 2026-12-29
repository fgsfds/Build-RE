; Fill bytes from a rotating dword pattern using aligned dword stores.
; EAX: destination, EDX: pattern, ECX: byte count. Retain the original byte probes,
; rotations, alignment stores, dword helper entry, and residual-byte handling.
fill_pattern:
    db 11, 201 ; or ecx, ecx (load-form encoding)
    je short fill_return_bytes
    cmp [eax], dl
fill_align_byte:
    test al, 3
    je short fill_aligned
    mov [eax], dl
    inc eax
    ror edx, 8
    dec ecx
    jne short fill_align_byte
fill_aligned:
    push ecx
    shr ecx, 2
    call fill_pattern_dwords
    pop ecx
    and ecx, 3
    je short fill_return_bytes
    mov [eax], dl
    dec ecx
    je short fill_return_bytes
    mov [eax + 1], dh
    dec ecx
    je short fill_return_bytes
    mov [eax + 2], dl
fill_return_bytes:
    ret
fill_pattern_dwords:
    db 11, 201 ; or ecx, ecx (load-form encoding)
    je short fill_return_dwords
fill_align_dword:
    test al, 31
    je short fill_aligned_run
    mov [eax], edx
    lea eax, [eax + 4]
    dec ecx
    jne short fill_align_dword
fill_aligned_run:
    push ecx
    shr ecx, 2
    je short fill_remaining_dwords
fill_store_block:
    mov [eax], edx
    mov [eax + 4], edx
    dec ecx
    mov [eax + 8], edx
    mov [eax + 12], edx
    je short fill_advance_half_block
    cmp [eax + 32], dl
    mov [eax + 16], edx
    mov [eax + 20], edx
    dec ecx
    mov [eax + 24], edx
    mov [eax + 28], edx
    lea eax, [eax + 32]
    jne short fill_store_block
    lea eax, [eax - 16]
fill_advance_half_block:
    lea eax, [eax + 16]
fill_remaining_dwords:
    pop ecx
    and ecx, 3
    je short fill_return_dwords
    mov [eax], edx
    lea eax, [eax + 4]
    dec ecx
    je short fill_return_dwords
    mov [eax], edx
    lea eax, [eax + 4]
    dec ecx
    je short fill_return_dwords
    mov [eax], edx
    lea eax, [eax + 4]
fill_return_dwords:
    ret
