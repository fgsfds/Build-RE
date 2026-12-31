; Preserve the card's alias probe and its three outcomes. EAX supplies
; the byte address. AL returns zero on failure, one for the first bank
; and two for an independent upper bank. A failed pattern test leaves
; its final writes in place. Do not restore these early exits.
lot7p_test_voice_memory_:
    push ebp
    mov ebp, esp
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 18h
    mov ebx, eax
    mov ecx, eax
    call lot7p_voice_read_
    xor cl, 20h
    mov byte ptr [ebp - 24h], al
    mov byte ptr [ebp - 20h], al
    mov eax, ecx
    mov edx, 55h
    call lot7p_voice_read_
    mov byte ptr [ebp - 1ch], al
    mov byte ptr [ebp - 28h], al
    mov eax, ebx
    call lot7p_voice_write_
    mov eax, ecx
    xor edx, edx
    call lot7p_voice_write_
    mov eax, ebx
    call lot7p_voice_read_
    cmp al, 55h
    je short dram_clear
    xor al, al
    jmp dram_done
dram_clear:
    mov eax, ebx
    xor edx, edx
    call lot7p_voice_write_
    mov edx, 55h
    mov eax, ecx
    call lot7p_voice_write_
    mov eax, ebx
    call lot7p_voice_read_
    test al, al
    je short dram_alternate
    xor al, al
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
dram_alternate:
    mov edx, 0aah
    mov eax, ebx
    call lot7p_voice_write_
    mov eax, ecx
    xor edx, edx
    call lot7p_voice_write_
    mov eax, ebx
    call lot7p_voice_read_
    cmp al, 0aah
    je short dram_ones
    xor al, al
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
dram_ones:
    mov edx, 0ffh
    mov eax, ebx
    call lot7p_voice_write_
    mov eax, ecx
    xor edx, edx
    call lot7p_voice_write_
    mov eax, ebx
    call lot7p_voice_read_
    cmp al, 0ffh
    je short dram_restore
    xor al, al
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
dram_restore:
    cmp ebx, 3ffffh
    ja short dram_banks
    xor edx, edx
    mov eax, ebx
    mov dl, byte ptr [ebp - 24h]
    call lot7p_voice_write_
    xor edx, edx
    mov eax, ecx
    mov dl, byte ptr [ebp - 1ch]
    call lot7p_voice_write_
    mov al, 1
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
; Compare corresponding offsets in each lower 256 KiB bank.
; Save the tested byte before writing the alternating pattern.
dram_banks:
    mov edx, ebx
    shr edx, 12h
    xor edi, edi
    mov dword ptr [ebp - 2ch], edx
    jmp short dram_more
dram_probe:
    cmp di, word ptr [ebp - 2ch]
    je short dram_ready
    xor edx, edx
    mov esi, ebx
    mov dx, di
    and esi, 3ffffh
    shl edx, 12h
    or esi, edx
    mov eax, esi
    mov edx, 0aah
    call lot7p_voice_read_
    mov byte ptr [ebp - 18h], al
    mov eax, esi
    call lot7p_voice_write_
    mov eax, ecx
    xor edx, edx
    call lot7p_voice_write_
    mov eax, ebx
    call lot7p_voice_read_
    cmp al, 0aah
    jne short dram_next
    xor edx, edx
    mov eax, ebx
    mov dl, byte ptr [ebp - 20h]
    call lot7p_voice_write_
    xor edx, edx
    mov eax, ecx
    mov dl, byte ptr [ebp - 28h]
    call lot7p_voice_write_
    xor al, al
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
dram_next:
    xor edx, edx
    mov eax, esi
    mov dl, byte ptr [ebp - 18h]
    inc edi
    call lot7p_voice_write_
dram_more:
    cmp di, 4
    jne short dram_probe
; Recover the original pair even when the two addresses alias.
dram_ready:
    xor edx, edx
    mov eax, ebx
    mov dl, byte ptr [ebp - 20h]
    call lot7p_voice_write_
    xor edx, edx
    mov eax, ecx
    mov dl, byte ptr [ebp - 28h]
    call lot7p_voice_write_
    mov al, 2
dram_done:
    lea esp, [ebp - 14h]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret
