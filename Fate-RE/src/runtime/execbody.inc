; DOS EXEC saves and restores SS:ESP around INT 21h and returns via the
; runtime status translator. Share all instructions across the two builds.
__dospawn:
    push ebp
    mov ebp, esp
    push esi
    push edi
    push edx
    push ecx
    push ebx
    push es
    push ds
    mov ax, ss
    mov ds, ax
    mov eax, dword ptr [ebp + 014h]
    mov dword ptr [exec_environment], eax
    seg_word
    mov [exec_environment_selector], ds
    sub eax, eax
    mov dword ptr [exec_fcb1_offset], eax
    mov dword ptr [exec_fcb2_offset], eax
    mov word ptr [exec_fcb1_selector], ax
    mov word ptr [exec_fcb2_selector], ax
    mov dword ptr [exec_reserved_1], eax
    mov dword ptr [exec_reserved_2], eax
    mov eax, dword ptr [ebp + 010h]
    mov dword ptr [exec_command_tail], eax
    seg_word
    mov [exec_command_selector], ds
    push ds
    pop es
    push ebp
    push es
    push ds
    seg_word
    mov [saved_stack_selector], ss
    mov dword ptr [saved_stack_pointer], esp
    seg_word
    mov [saved_data_selector], ds
    db 03eh ; Preserve the original DS prefix on the immediate load.
    mov ebx, offset exec_environment
    cmp dword ptr [ebp + 8], 1
    jne short select_load_and_execute
    mov al, 4
    xor ecx, ecx
    jmp short prepare_exec

select_load_and_execute:
    xor al, al

prepare_exec:
    clc
    push eax
    mov ah, 0bh
    int 021h
    pop eax
    mov dword ptr [__child], 1
    mov edx, dword ptr [ebp + 0ch]
    mov ah, 04bh
    int 021h
    seg_word
    mov ss, [saved_stack_selector]
    mov esp, dword ptr [saved_stack_pointer]
    seg_word
    mov ds, [saved_data_selector]
    pop ds
    mov dword ptr [__child], 0
    pop es
    pop ebp
    jb short convert_exec_status
    mov ah, 04dh
    int 021h

convert_exec_status:
    sbb edx, edx
    movzx eax, ax
    call _dosretax_
    pop ds
    pop es
    pop ebx
    pop ecx
    pop edx
    pop edi
    pop esi
    pop ebp
    ret
