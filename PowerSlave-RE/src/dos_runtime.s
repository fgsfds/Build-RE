# DOS runtime at load [0x09bd,0x2620), reconstructed from the pinned stub.
# PowerSlave-RE restoration (2026-11-24). See docs/DOS-STUB-SOURCE.md.
.intel_syntax noprefix
.intel_mnemonic
.code16
.text

# Standalone bindings. A complete stub supplies these names from its labels.
.ifndef complete_mz_stub
    .globl ps_module_start, ps_module_end
    .set ps_module_start, dos_runtime_start
    .set ps_module_end, dos_runtime_end
    .equ dos_runtime_origin, 0x09bd
    .equ exit_hook_shared, 0x01e6
    .equ argv_entry_count, 0x01ea
    .equ argument_buffer_pointer, 0x01ec
    .equ environ_pointer, 0x01f0
    .equ environment_storage_pointer, 0x01f2
    .equ current_break, 0x01f4
    .equ psp_segment, 0x01f6
    .equ dos_version_major, 0x01f8
    .equ dos_mode, 0x01fa
    .equ stack_low, 0x01fc
    .equ stack_top, 0x01fe
    .equ close_overlay_file, 0x020e
    .equ command_line_pointer, 0x0216
    .equ program_name_pointer, 0x021a
    .equ static_stdio_streams, 0x021e
    .equ stderr_status_flags, 0x0241
    .equ standard_streams_end, 0x0264
    .equ exec_shrink_paragraph_count, 0x0281
    .equ static_stdio_streams_end, 0x0336
    .equ dgroup_word_0337, 0x0337
    .equ dos_error_map, 0x033c
    .equ heap_first_region, 0x0350
    .equ heap_region_cursor, 0x0352
    .equ near_heap_root, 0x0354
    .equ heap_region_threshold, 0x035a
    .equ heap_free_watermark, 0x035c
    .equ heap_search_limit, 0x035e
    .equ heap_growth_count, 0x0360
    .equ heap_last_block, 0x0366
    .equ heap_growth_minimum, 0x036a
    .equ saved_stack_segment, 0x036c
    .equ exec_reservation_paragraphs, 0x0370
    .equ exec_jump_offset, 0x0372
    .equ exec_jump_segment, 0x0374
    .equ exec_parameter_size, 0x0376
    .equ exec_routine_pointer, 0x0378
    .equ heap_enabled, 0x037a
    .equ dgroup_word_037c, 0x037c
    .equ handle_limit, 0x037e
    .equ handle_mode_pointer, 0x03a8
    .equ closed_stream_list, 0x0422
    .equ active_stream_list, 0x0424
    .equ program_argv, 0x0426
    .equ program_argc, 0x0428
    .equ heap_growth_flag, 0x042a

    .set puts_stdout, dos_runtime_start + (0x02b3 - dos_runtime_origin)
    .set get_errno_address, dos_runtime_start + (0x02d1 - dos_runtime_origin)
    .set get_doserrno_address, dos_runtime_start + (0x02d5 - dos_runtime_origin)
    .set terminate_with_message, dos_runtime_start + (0x054a - dos_runtime_origin)
    .set cstr_length, dos_runtime_start + (0x0586 - dos_runtime_origin)
    .set cstr_find_char, dos_runtime_start + (0x05ea - dos_runtime_origin)
    .set cstr_copy, dos_runtime_start + (0x06cf - dos_runtime_origin)
    .set cstr_concat, dos_runtime_start + (0x070e - dos_runtime_origin)
.endif

.equ exec_psp_memory_limit, 2
.set execve_loader_offset, dos_runtime_origin + (execve_loader - dos_runtime_start)
.set stack_overflow_message_offset, dos_runtime_origin + (stack_overflow_message - dos_runtime_start)
.set exec_overlay_helper_offset, dos_runtime_origin + (exec_overlay_helper - dos_runtime_start)
.set exec_program_helper_offset, dos_runtime_origin + (exec_program_helper - dos_runtime_start)
.set interrupt_vector_thunks_offset, dos_runtime_origin + (interrupt_vector_thunks - dos_runtime_start)
.set exec_overlay_stack_segment_offset, exec_overlay_stack_segment - exec_overlay_helper
.set exec_overlay_stack_pointer_offset, exec_overlay_stack_pointer - exec_overlay_helper
.set exec_overlay_entry_segment_offset, exec_overlay_entry_segment - exec_overlay_helper
.set exec_overlay_entry_offset_offset, exec_overlay_entry_offset - exec_overlay_helper
.set exec_overlay_helper_size, exec_program_helper - exec_overlay_helper
.set exec_program_helper_size, transfer_to_exec_helper - exec_program_helper

# Both copied helpers start at offset zero in their destination CS.
# Message displacements are relative to the start of that copy.
.macro exec_error_path base, continuation, errors
    .set .Lformat_offset\@, .Lformat_error\@ - \base
    .set .Lenvironment_offset\@, .Lenvironment_error\@ - \base
    .set .Lmemory_offset\@, .Lmemory_error\@ - \base
    push cs
    pop ds
    int 0x21
    jae \continuation
    cmp al, 1
    jne .Lcheck_bad_format\@
    mov dx, OFFSET FLAT:.Lformat_offset\@
    nop
    jmp .Lprint_exec_error\@
.Lcheck_bad_format\@:
    cmp al, 11
    jne .Lcheck_bad_environment\@
    mov dx, OFFSET FLAT:.Lformat_offset\@
    nop
    jmp .Lprint_exec_error\@
.Lcheck_bad_environment\@:
    cmp al, 10
    jne .Lreport_no_memory\@
    mov dx, OFFSET FLAT:.Lenvironment_offset\@
    nop
    jmp .Lprint_exec_error\@
.Lreport_no_memory\@:
    mov dx, OFFSET FLAT:.Lmemory_offset\@
    nop
.Lprint_exec_error\@:
    mov ah, 9
    int 0x21
    mov al, 0xff
    mov ah, 0x4c
    int 0x21
\errors:
.Lformat_error\@:
    .ascii "Bad format on exec\r\n$"
.Lenvironment_error\@:
    .ascii "Bad environment on exec\r\n$"
.Lmemory_error\@:
    .ascii "Not enough memory on exec\r\n$"
.endm

# Offset vector*3 addresses each thunk. DOS absolute disk interrupts use
# dedicated continuations to remove the flags word those services leave behind.
.macro interrupt_vector_thunk vector
    .if \vector == 3
        int3
        nop
        ret
    .elseif \vector == 0x25
        {disp16} jmp interrupt_absolute_disk_read
    .elseif \vector == 0x26
        {disp16} jmp interrupt_absolute_disk_write
    .else
        int \vector
        ret
    .endif
.endm

dos_runtime_start:

initialize_argv:
    push bp
    {store} mov bp, sp
    push bx
    push cx
    push dx
    push si
    sub sp, 2
    lea bx, [bp - 0xa]
    mov ax, word ptr [command_line_pointer]
    {store} xor dx, dx
    call scan_command_arguments
    {store} mov si, ax
    inc si
    mov bx, word ptr [bp - 0xa]
    {store} mov ax, si
    sub bx, word ptr [command_line_pointer]
    shl ax, 1
    inc bx
    {noimm8s} add ax, 2
    {store} add ax, bx
    call allocate_near_heap
    {store} mov cx, ax
    test ax, ax
    je .Lruntime_0a28
    {store} add ax, bx
    mov dx, word ptr [command_line_pointer]
    mov word ptr [argument_buffer_pointer], ax
    {store} mov ax, cx
    call copy_memory
    mov bx, word ptr [argument_buffer_pointer]
    mov ax, word ptr [program_name_pointer]
    mov word ptr [bx], ax
    lea bx, [bp - 0xa]
    mov dx, word ptr [argument_buffer_pointer]
    {store} mov ax, cx
    add dx, 2
    call scan_command_arguments
    {store} mov bx, si
    mov ax, word ptr [argument_buffer_pointer]
    shl bx, 1
    {store} add bx, ax
    mov word ptr [bx], 0
    mov word ptr [argv_entry_count], si
    jmp .Lruntime_0a2e

.Lruntime_0a28:
    mov word ptr [argument_buffer_pointer], ax
    mov word ptr [argv_entry_count], ax

.Lruntime_0a2e:
    mov ax, word ptr [argument_buffer_pointer]
    mov word ptr [program_argc], si
    mov word ptr [program_argv], ax
    lea sp, [bp - 8]
    pop si
    pop dx
    pop cx
    pop bx
    pop bp
    ret

scan_command_arguments:
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 8
    {store} mov si, ax
    mov word ptr [bp - 8], bx
    mov word ptr [bp - 4], 0

.Lruntime_0a54:
    cmp byte ptr [si], 0x20
    je .Lruntime_0a5e
    cmp byte ptr [si], 9
    jne .Lruntime_0a61

.Lruntime_0a5e:
    inc si
    jmp .Lruntime_0a54

.Lruntime_0a61:
    cmp byte ptr [si], 0
    je .Lruntime_0aa1
    cmp byte ptr [si], 0x22
    jne .Lruntime_0aa6
    inc si
    mov word ptr [bp - 6], si
    {store} mov bx, si

.Lruntime_0a71:
    cmp byte ptr [si], 0x22
    je .Lruntime_0aa4
    cmp byte ptr [si], 0
    je .Lruntime_0aa4
    cmp byte ptr [si], 0x5c
    jne .Lruntime_0a8d
    cmp byte ptr [si + 1], 0x22
    je .Lruntime_0a8c
    cmp byte ptr [si + 1], 0x5c
    jne .Lruntime_0a8d

.Lruntime_0a8c:
    inc si

.Lruntime_0a8d:
    lea ax, [si + 1]
    test dx, dx
    je .Lruntime_0a9d
    mov cl, byte ptr [si]
    {store} mov si, ax
    mov byte ptr [bx], cl
    inc bx
    jmp .Lruntime_0a71

.Lruntime_0a9d:
    {store} mov si, ax
    jmp .Lruntime_0a71

.Lruntime_0aa1:
    {disp16} jmp .Lruntime_0b18

.Lruntime_0aa4:
    jmp .Lruntime_0ada

.Lruntime_0aa6:
    mov word ptr [bp - 6], si
    {store} mov bx, si

.Lruntime_0aab:
    cmp byte ptr [si], 0
    je .Lruntime_0ada
    cmp byte ptr [si], 0x20
    je .Lruntime_0ada
    cmp byte ptr [si], 9
    je .Lruntime_0ada
    cmp byte ptr [si], 0x5c
    jne .Lruntime_0ac6
    cmp byte ptr [si + 1], 0x22
    jne .Lruntime_0ac6
    inc si

.Lruntime_0ac6:
    lea ax, [si + 1]
    test dx, dx
    je .Lruntime_0ad6
    mov cl, byte ptr [si]
    {store} mov si, ax
    mov byte ptr [bx], cl
    inc bx
    jmp .Lruntime_0aab

.Lruntime_0ad6:
    {store} mov si, ax
    jmp .Lruntime_0aab

.Lruntime_0ada:
    lea ax, [si + 1]
    mov word ptr [bp - 2], ax
    mov ax, word ptr [bp - 4]
    inc ax
    test dx, dx
    je .Lruntime_0b0a
    mov di, word ptr [bp - 4]
    shl di, 1
    {store} add di, dx
    mov cx, word ptr [bp - 6]
    mov word ptr [di], cx
    mov word ptr [bp - 4], ax
    cmp byte ptr [si], 0
    jne .Lruntime_0b01
    mov byte ptr [bx], 0
    jmp .Lruntime_0b18

.Lruntime_0b01:
    mov si, word ptr [bp - 2]
    mov byte ptr [bx], 0
    jmp .Lruntime_0a54

.Lruntime_0b0a:
    mov word ptr [bp - 4], ax
    cmp byte ptr [si], 0
    je .Lruntime_0b18
    mov si, word ptr [bp - 2]
    jmp .Lruntime_0a54

.Lruntime_0b18:
    mov bx, word ptr [bp - 8]
    mov ax, word ptr [bp - 4]
    mov word ptr [bx], si
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop cx
    ret

initialize_environment:
    push bx
    push cx
    push dx
    push si
    push di
    push es
    push bp
    {store} mov bp, sp
    sub sp, 2
    cmp word ptr [environ_pointer], 0
    jne .Lruntime_0b67
    mov bx, 0x2c
    mov es, word ptr [psp_segment]
    {store} xor di, di
    mov ax, word ptr es:[bx]
    {store} xor dx, dx
    mov word ptr [bp - 2], ax
    mov es, ax
    {store} xor bx, bx

.Lruntime_0b4f:
    cmp byte ptr es:[bx], 0
    je .Lruntime_0b6a

.Lruntime_0b55:
    lea si, [bx + 1]
    cmp byte ptr es:[bx], 0
    je .Lruntime_0b62
    {store} mov bx, si
    jmp .Lruntime_0b55

.Lruntime_0b62:
    {store} mov bx, si
    inc dx
    jmp .Lruntime_0b4f

.Lruntime_0b67:
    {disp16} jmp .Lruntime_0bdc

.Lruntime_0b6a:
    {store} mov ax, bx
    {store} sub ax, di
    jne .Lruntime_0b73
    mov ax, 1

.Lruntime_0b73:
    call allocate_near_heap
    {store} mov bx, ax
    {store} mov si, ax
    test ax, ax
    je .Lruntime_0bdc
    {store} mov ax, dx
    shl ax, 1
    {noimm8s} add ax, 2
    {store} add ax, dx
    call allocate_near_heap
    test ax, ax
    je .Lruntime_0bd7
    {store} mov bx, di
    mov word ptr [environ_pointer], ax
    {store} xor cx, cx
    {store} xor dx, dx
    mov es, word ptr [bp - 2]

.Lruntime_0b9a:
    cmp byte ptr es:[bx], 0
    je .Lruntime_0bb9
    mov di, word ptr [environ_pointer]
    {store} add di, dx
    mov word ptr [di], si

.Lruntime_0ba8:
    mov al, byte ptr es:[bx]
    inc bx
    mov byte ptr [si], al
    inc si
    test al, al
    jne .Lruntime_0ba8
    add dx, 2
    inc cx
    jmp .Lruntime_0b9a

.Lruntime_0bb9:
    mov bx, word ptr [environ_pointer]
    {store} add bx, dx
    mov word ptr [bx], 0
    add dx, 2
    mov ax, word ptr [environ_pointer]
    {store} mov bx, cx
    {store} add ax, dx
    {store} xor dx, dx
    mov word ptr [environment_storage_pointer], ax
    call fill_memory
    jmp .Lruntime_0bdc

.Lruntime_0bd7:
    {store} mov ax, bx
    call free_near_heap

.Lruntime_0bdc:
    {store} mov sp, bp
    pop bp
    pop es
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret

translate_dos_status:
    test dx, dx
    jne .Lruntime_0bed
    {store} xor ax, ax
    ret

.Lruntime_0bed:
    test dx, dx
    jne set_dos_error
    ret

set_invalid_argument:
    push bx
    call get_errno_address
    {store} mov bx, ax
    mov ax, 0xffff
    mov word ptr [bx], 9
    pop bx
    ret

set_dos_error:
    push bx
    push cx
    push dx
    push si
    {store} mov bx, ax
    {store} xor ah, ah
    {store} mov dl, al
    {store} mov cx, ax
    call get_doserrno_address
    {store} mov si, ax
    mov word ptr [si], cx
    cmp bx, 0x100
    jae .Lruntime_0c4c
    cmp byte ptr [dos_version_major], 3
    jb .Lruntime_0c3a
    cmp bl, 0x50
    jne .Lruntime_0c2a
    mov dl, 0xe
    jmp .Lruntime_0c3a

.Lruntime_0c2a:
    cmp bl, 0x22
    jb .Lruntime_0c33
    mov dl, 0x13
    jmp .Lruntime_0c3a

.Lruntime_0c33:
    cmp bl, 0x20
    jb .Lruntime_0c3a
    mov dl, 5

.Lruntime_0c3a:
    cmp dl, 0x13
    jbe .Lruntime_0c41
    mov dl, 0x13

.Lruntime_0c41:
    {store} mov bl, dl
    {store} xor bh, bh
    mov al, byte ptr [bx + dos_error_map]
    cbw
    jmp .Lruntime_0c50

.Lruntime_0c4c:
    {store} mov al, bh
    {store} xor ah, ah

.Lruntime_0c50:
    {store} mov si, ax
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], si
    mov ax, 0xffff
    pop si
    pop dx
    pop cx
    pop bx
    ret

allocate_near_heap:
    push bx
    push cx
    push dx
    push es
    push bp
    {store} mov bp, sp
    sub sp, 2
    {store} mov cx, ax
    test ax, ax
    je .Lruntime_0cac

.Lruntime_0c71:
    mov byte ptr [bp - 2], 0

.Lruntime_0c75:
    mov bx, near_heap_root
    mov dx, ds
    {store} mov ax, cx
    call allocate_heap_block
    {store} mov bx, ax
    test ax, ax
    jne .Lruntime_0ca5
    cmp byte ptr [bp - 2], 0
    jne .Lruntime_0c94
    {store} mov ax, cx
    call grow_near_heap
    test ax, ax
    jne .Lruntime_0c9f

.Lruntime_0c94:
    {store} mov ax, cx
    call heap_growth_unavailable
    test ax, ax
    je .Lruntime_0ca5
    jmp .Lruntime_0c71

.Lruntime_0c9f:
    mov byte ptr [bp - 2], 1
    jmp .Lruntime_0c75

.Lruntime_0ca5:
    mov byte ptr [heap_growth_flag], 0
    {store} mov ax, bx

.Lruntime_0cac:
    {store} mov sp, bp
    pop bp
    pop es
    pop dx
    pop cx
    pop bx
    ret

copy_bounded_cstr:
    push cx
    push si
    push di
    push es
    {store} mov si, dx
    test bx, bx
    je .Lruntime_0cd8
    {store} mov di, ax
    mov dx, ds
    {store} mov cx, bx
    mov es, dx
    push di

.Lruntime_0cc7:
    lodsb
    stosb
    test al, al
    loopne .Lruntime_0cc7
    {store} xor ax, ax
    shr cx, 1
    rep stosw
    {store} adc cx, cx
    rep stosb
    pop ax

.Lruntime_0cd8:
    pop es
    pop di
    pop si
    pop cx
    ret

execve_loader:
    push ax
    mov ax, 0x116
    call check_stack_space
    pop ax
    push cx
    push si
    push di
    push es
    push bp
    {store} mov bp, sp
    sub sp, 0xf6
    push ax
    push dx
    push bx
    sub bp, 0x80
    lea ax, [bp + 0xa]
    mov dx, word ptr [bp - 0x78]
    mov bx, 0x4b
    call copy_bounded_cstr
    lea ax, [bp + 0xa]
    mov dx, 0x5c
    call find_last_cstr_character
    mov dx, 0x2e
    test ax, ax
    jne .Lruntime_0d16
    lea ax, [bp + 0xa]

.Lruntime_0d16:
    call cstr_find_char
    test ax, ax
    jne .Lruntime_0d51
    lea ax, [bp + 0xa]
    mov dx, 0x198
    call cstr_concat
    {store} xor ax, ax
    push ax
    mov ax, 0x200
    push ax
    lea ax, [bp + 0xa]
    push ax
    call open_file_handle
    add sp, 6
    {store} mov si, ax
    {noimm8s} cmp ax, 0xffff
    jne .Lruntime_0d74
    lea ax, [bp + 0xa]
    mov dx, 0x2e
    call find_last_cstr_character
    {store} mov di, ax
    push ds
    pop es
    mov si, 0x19d
    movsw
    movsw
    movsb

.Lruntime_0d51:
    {store} xor ax, ax
    push ax
    mov ax, 0x200
    push ax
    lea ax, [bp + 0xa]
    push ax
    call open_file_handle
    {store} mov dx, ax
    add sp, 6
    {store} mov si, ax
    call get_errno_address
    {store} mov di, ax
    mov word ptr [di], 1
    cmp dx, -1
    je .Lruntime_0d9b

.Lruntime_0d74:
    {store} mov ax, si
    lea dx, [bp + 0x5a]
    mov bx, 0x1c
    call read_file_handle
    {noimm8s} cmp ax, 0xffff
    jne .Lruntime_0d9e
    {store} mov ax, si
    call close_file_handle
    call get_errno_address
    {store} mov si, ax
    mov word ptr [si], 3
    call get_doserrno_address
    {store} mov si, ax
    mov word ptr [si], 0xb

.Lruntime_0d9b:
    jmp .Lruntime_0e81

.Lruntime_0d9e:
    cmp word ptr [bp + 0x5a], 0x5a4d
    je .Lruntime_0dac
    cmp word ptr [bp + 0x5a], 0x4d5a
    jne .Lruntime_0db1

.Lruntime_0dac:
    mov di, 1
    jmp .Lruntime_0db3

.Lruntime_0db1:
    {store} xor di, di

.Lruntime_0db3:
    mov word ptr [bp + 0x7e], di
    test di, di
    je .Lruntime_0dd8
    mov cl, 5
    mov dx, word ptr [bp + 0x5e]
    shl dx, cl
    mov di, word ptr [bp + 0x5c]
    add di, 0xf
    mov cl, 4
    shr di, cl
    sub dx, 0x20
    {store} add di, dx
    add di, word ptr [bp + 0x64]
    sub di, word ptr [bp + 0x62]
    jmp .Lruntime_0df8

.Lruntime_0dd8:
    {store} mov ax, si
    {store} xor bx, bx
    {store} xor cx, cx
    mov dx, 2
    call seek_file_handle
    add ax, 0x80
    {store} adc dx, di
    {noimm8s} add ax, 0xf
    {store} adc dx, di
    mov bx, 0x10
    {store} xor cx, cx
    call signed_long_divide
    {store} mov di, ax

.Lruntime_0df8:
    {store} mov ax, si
    call close_file_handle
    lea ax, [bp + 0xa]
    mov bx, word ptr [bp - 0x7a]
    mov word ptr [bx], ax
    mov ax, 1
    push ax
    lea ax, [bp + 0x76]
    push ax
    lea ax, [bp + 0x7c]
    push ax
    {store} mov ax, bx
    mov dx, word ptr [bp - 0x7c]
    lea bx, [bp + 0x7a]
    lea cx, [bp + 0x78]
    call make_temporary_file
    {store} mov si, ax
    {noimm8s} cmp ax, 0xffff
    je .Lruntime_0e81
    mov ax, word ptr [bp - 0x78]
    call cstr_length
    {store} mov dx, ax
    add dx, 0xf
    mov cl, 4
    shr dx, cl
    mov ax, 0x10
    add ax, word ptr [exec_reservation_paragraphs]
    {store} add ax, dx
    {store} add di, ax
    lea ax, [bp + 0xa]
    mov dx, word ptr [bp - 0x7a]
    lea bx, [bp - 0x76]
    {store} xor cx, cx
    call build_exec_command_tail
    {store} mov ax, di
    mov dx, word ptr [bp + 0x7c]
    {store} mov bx, si
    call build_exec_environment
    test ax, ax
    je .Lruntime_0e7b
    push word ptr [bp + 0x6e]
    push word ptr [bp + 0x70]
    push word ptr [bp + 0x6a]
    push word ptr [bp + 0x68]
    push word ptr [bp + 0x7e]
    lea ax, [bp - 0x76]
    push ax
    lea ax, [bp + 0xa]
    push ax
    push cs
    # Preserve the legacy DS override on this near call.
    ds
    call transfer_to_exec_helper
    add sp, 0xe

.Lruntime_0e7b:
    mov ax, word ptr [bp + 0x7a]
    call free_near_heap

.Lruntime_0e81:
    mov ax, 0xffff
    lea sp, [bp + 0x80]

.Lruntime_0e88:
    pop bp
    pop es
    pop di
    pop si
    pop cx
    ret

get_first_dos_block_segment:
    mov ax, 0x22
    call check_stack_space
    push bx
    push cx
    push dx
    push es
    push bp
    {store} mov bp, sp
    sub sp, 0x16
    mov byte ptr [bp - 0x15], 0x52
    mov ax, 0x21
    lea dx, [bp - 0x16]
    lea bx, [bp - 0x16]
    lea cx, [bp - 8]
    call call_interrupt_with_segments
    mov bx, word ptr [bp - 0x14]
    dec bx
    dec bx
    {store} xor dx, dx
    mov ax, word ptr [bp - 8]
    {store} add bx, dx
    {store} adc ax, dx
    mov es, ax
    mov ax, word ptr es:[bx]
    inc ax
    {store} mov sp, bp
    pop bp
    pop es

.Lruntime_0ec9:
    pop dx
    pop cx
    pop bx
    ret

expand_dos_memory_block:
    push ax
    mov ax, 8
    call check_stack_space
    pop ax
    push bx
    push dx
    push es
    {store} mov dx, ax
    mov es, ax
    {store} xor bx, bx
    dec bx
    mov ah, 0x4a
    int 0x21
    mov es, dx
    mov ah, 0x4a
    int 0x21
    {store} sbb bx, bx
    pop es
    pop dx
    pop bx
    ret

allocate_dos_memory:
    push ax
    mov ax, 8
    call check_stack_space
    pop ax
    push bx
    push cx
    push dx
    {store} mov bx, ax
    mov ah, 0x48
    int 0x21
    {store} sbb bx, bx
    {store} mov cx, ax
    {store} mov dx, ax
    test bx, bx
    jge .Lruntime_0f0e
    {store} xor ax, ax
    jmp .Lruntime_0ec9

.Lruntime_0f0e:
    call expand_dos_memory_block
    {store} mov ax, cx
    jmp .Lruntime_0ec9

shrink_dos_memory_block:
    push ax
    mov ax, 8
    call check_stack_space
    pop ax
    push bx
    push cx
    push es
    {store} mov cx, ax
    dec cx
    {store} xor bx, bx
    mov es, cx
    mov cx, word ptr es:[bx + 3]
    {store} mov bx, dx
    inc bx
    {store} cmp cx, bx
    jae .Lruntime_0f36
    {store} xor ax, ax
    jmp .Lruntime_0f47

.Lruntime_0f36:
    {store} sub cx, bx
    {store} mov bx, cx
    mov es, ax
    mov ah, 0x4a
    int 0x21
    {store} sbb bx, bx
    {store} mov ax, dx
    call allocate_dos_memory

.Lruntime_0f47:
    pop es
    pop cx
    pop bx
    ret

flush_exec_streams:
    mov ax, 2
    call check_stack_space
    call word ptr [exit_hook_shared]
    ret

build_exec_environment:
    push ax
    mov ax, 0x16
    call check_stack_space
    pop ax
    push cx
    push si
    push di
    push es
    push bp
    {store} mov bp, sp
    push ax
    push ax
    push dx
    push bx
    {store} xor si, si
    {store} xor di, di
    {store} xor cx, cx
    jmp .Lruntime_0f7a

.Lruntime_0f71:
    {store} xor bx, bx
    mov es, ax
    mov word ptr es:[bx], cx
    {store} mov cx, ax

.Lruntime_0f7a:
    mov ax, 1
    call allocate_dos_memory
    test ax, ax
    jne .Lruntime_0f71
    cmp byte ptr [dos_version_major], 2
    jne .Lruntime_0f9d
    test cx, cx
    je .Lruntime_0fde
    {store} mov ax, cx
    mov dx, exec_shrink_paragraph_count
    call shrink_dos_memory_block
    {store} mov di, ax
    test ax, ax
    je .Lruntime_0fde

.Lruntime_0f9d:
    mov word ptr [bp - 2], cx
    jmp .Lruntime_0fbc

.Lruntime_0fa2:
    mov ax, word ptr [bp - 2]
    mov dx, word ptr [bp - 8]
    call shrink_dos_memory_block
    {store} mov si, ax
    test ax, ax
    jne .Lruntime_0fc2
    {store} xor bx, bx
    mov es, word ptr [bp - 2]
    mov ax, word ptr es:[bx]
    mov word ptr [bp - 2], ax

.Lruntime_0fbc:
    cmp word ptr [bp - 2], 0
    jne .Lruntime_0fa2

.Lruntime_0fc2:
    test si, si
    je .Lruntime_0fde
    mov ax, word ptr [psp_segment]
    jmp .Lruntime_0fe2

.Lruntime_0fcb:
    add ax, word ptr es:[bx + 3]
    cmp byte ptr es:[bx], 0x4d
    je .Lruntime_0fe1
    {store} sub ax, dx
    cmp ax, word ptr [bp - 4]
    jb .Lruntime_0fde
    jmp .Lruntime_0ff7

.Lruntime_0fde:
    jmp .Lruntime_108d

.Lruntime_0fe1:
    inc ax

.Lruntime_0fe2:
    {store} cmp ax, si
    jae .Lruntime_0ff7
    {store} mov dx, ax
    dec dx
    {store} xor bx, bx
    mov es, dx
    mov dx, word ptr es:[bx + 1]
    cmp dx, word ptr [psp_segment]
    je .Lruntime_0fcb

.Lruntime_0ff7:
    mov es, word ptr [psp_segment]
    {store} xor bx, bx
    mov word ptr es:[bx + 0x2c], si
    mov cl, 4
    mov ax, word ptr [bp - 8]
    shl ax, cl
    push ax
    mov ax, word ptr [bp - 6]
    {store} xor dx, dx
    {store} mov bx, si
    {store} xor cx, cx
    call copy_far_memory
    call flush_exec_streams

.Lruntime_1018:
    call get_first_dos_block_segment

.Lruntime_101b:
    {store} mov dx, ax
    dec dx
    {store} xor bx, bx
    mov es, dx
    mov dx, word ptr es:[bx + 1]
    cmp dx, word ptr [psp_segment]
    jne .Lruntime_1034
    {store} cmp ax, dx
    je .Lruntime_1034
    {store} cmp ax, si
    jne .Lruntime_1083

.Lruntime_1034:
    {store} mov dx, ax
    dec dx
    {store} xor bx, bx
    mov es, dx
    cmp byte ptr es:[bx], 0x4d
    je .Lruntime_107c
    mov ax, word ptr [psp_segment]
    call expand_dos_memory_block
    mov ax, word ptr [psp_segment]
    dec ax
    mov es, ax
    mov ax, word ptr [psp_segment]
    add ax, word ptr es:[bx + 3]
    mov es, word ptr [psp_segment]
    mov word ptr es:[bx + 2], ax
    mov ax, word ptr [psp_segment]
    dec ax
    mov es, ax
    mov ax, word ptr es:[bx + 3]
    cmp ax, word ptr [bp - 4]
    jae .Lruntime_1077
    mov ax, 0x1a2
    call puts_stdout
    mov al, 0xff
    mov ah, 0x4c
    int 0x21

.Lruntime_1077:
    mov ax, 1
    jmp .Lruntime_10bc

.Lruntime_107c:
    add ax, word ptr es:[bx + 3]
    inc ax
    jmp .Lruntime_101b

.Lruntime_1083:
    mov es, ax
    mov ah, 0x49
    int 0x21
    {store} sbb dx, dx
    jmp .Lruntime_1018

.Lruntime_108d:
    test di, di
    je .Lruntime_1099
    mov es, di
    mov ah, 0x49
    int 0x21
    {store} sbb dx, dx

.Lruntime_1099:
    test si, si
    je .Lruntime_10b6
    mov es, si
    mov ah, 0x49
    int 0x21
    {store} sbb dx, dx
    jmp .Lruntime_10b6

.Lruntime_10a7:
    {store} xor bx, bx
    mov es, cx
    mov bx, word ptr es:[bx]
    mov ah, 0x49
    int 0x21
    {store} sbb dx, dx
    {store} mov cx, bx

.Lruntime_10b6:
    test cx, cx
    jne .Lruntime_10a7
    {store} xor ax, ax

.Lruntime_10bc:
    {store} mov sp, bp
    jmp .Lruntime_0e88

initialize_exec_pointer:
    mov ax, 2
    call check_stack_space
    mov word ptr [exec_routine_pointer], OFFSET FLAT:execve_loader_offset
    ret

copy_memory:
    push cx
    push si
    push di
    push es
    {store} mov di, ax
    {store} mov si, dx
    {store} mov cx, bx
    push di
    mov ax, ds
    mov es, ax
    shr cx, 1
    repne movsw
    {store} adc cx, cx
    repne movsb
    pop di
    {store} mov ax, di
    pop es
    pop di
    pop si
    pop cx
    ret

prepare_stream_buffer:
    push bx
    {store} mov bx, ax
    call initialize_stream_tty_mode
    cmp word ptr [bx + 0xa], 0
    jne .Lruntime_1118
    test byte ptr [bx + 7], 2
    je .Lruntime_1106
    mov word ptr [bx + 0xa], 0x86
    jmp .Lruntime_1118

.Lruntime_1106:
    test byte ptr [bx + 7], 4
    je .Lruntime_1113
    mov word ptr [bx + 0xa], 1
    jmp .Lruntime_1118

.Lruntime_1113:
    mov word ptr [bx + 0xa], 0x200

.Lruntime_1118:
    mov ax, word ptr [bx + 0xa]
    call allocate_near_heap
    mov word ptr [bx + 4], ax
    test ax, ax
    jne .Lruntime_113a
    and byte ptr [bx + 7], 0xf8
    lea ax, [bx + 0xc]
    or byte ptr [bx + 7], 4
    mov word ptr [bx + 4], ax
    mov word ptr [bx + 0xa], 1
    jmp .Lruntime_113e

.Lruntime_113a:
    or byte ptr [bx + 6], 8

.Lruntime_113e:
    mov ax, word ptr [bx + 4]
    mov word ptr [bx], ax
    mov word ptr [bx + 2], 0
    pop bx
    ret

flush_stream_buffer:
    push bx
    push cx
    push dx
    push si
    push di
    {store} mov si, ax
    {store} xor di, di
    test byte ptr [si + 7], 0x10
    je .Lruntime_1193
    and byte ptr [si + 7], 0xef
    test byte ptr [si + 6], 2
    je .Lruntime_1191
    cmp word ptr [si + 4], 0
    je .Lruntime_1191
    mov bx, word ptr [si + 2]
    mov dx, word ptr [si + 4]
    mov ax, word ptr [si + 8]
    call write_file_handle
    {noimm8s} cmp ax, 0xffff
    jne .Lruntime_117e
    {store} mov di, ax
    jmp .Lruntime_11cd

.Lruntime_117e:
    cmp ax, word ptr [si + 2]
    je .Lruntime_11d1
    call get_errno_address
    {store} mov di, ax
    mov word ptr [di], 0xc
    mov di, 0xffff
    jmp .Lruntime_11cd

.Lruntime_1191:
    jmp .Lruntime_11d1

.Lruntime_1193:
    cmp word ptr [si + 4], 0
    je .Lruntime_11d1
    and byte ptr [si + 6], 0xef
    test byte ptr [si + 7], 0x20
    jne .Lruntime_11d1
    mov ax, word ptr [si + 2]
    cwd
    {store} mov bx, dx
    {store} or bx, ax
    je .Lruntime_11c0
    {store} mov bx, ax
    {store} mov cx, dx
    mov dx, 1
    neg cx
    mov ax, word ptr [si + 8]
    neg bx
    {store} sbb cx, di
    call seek_file_handle

.Lruntime_11c0:
    cmp dx, -1
    jne .Lruntime_11d1
    {noimm8s} cmp ax, 0xffff
    jne .Lruntime_11d1
    mov di, 0xffff

.Lruntime_11cd:
    or byte ptr [si + 6], 0x20

.Lruntime_11d1:
    mov ax, word ptr [si + 4]
    mov word ptr [si], ax
    {store} mov ax, di
    mov word ptr [si + 2], 0
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret

fill_memory:
    push cx
    push di
    push es
    {store} mov cx, bx
    {store} mov di, ax
    {store} mov al, dl
    push di
    push ds
    pop es
    {store} mov ah, al
    shr cx, 1
    repne stosw
    {store} adc cx, cx
    repne stosb
    pop di
    {store} mov ax, di
    pop es
    pop di
    pop cx
    ret

free_near_heap:
    push bx
    push dx
    mov bx, near_heap_root
    mov dx, ds
    call release_heap_block
    mov byte ptr [heap_growth_flag], 0
    pop dx
    pop bx
    ret

allocate_heap_block:
    push si
    push di
    push cx
    push ds
    mov ds, dx
    {load} or ax, ax
    je .Lruntime_125f
    {noimm8s} add ax, 3
    jb .Lruntime_125f
    and al, 0xfe
    mov dx, 6
    {load} sub ax, dx
    cmc
    {load} sbb cx, cx
    {load} and ax, cx
    {load} add ax, dx
    cmp ax, word ptr [bx + 0xa]
    ja .Lruntime_125f
    mov si, word ptr [bx + 6]
    mov di, word ptr [bx + 8]
    {load} cmp ax, di
    ja .Lruntime_1243
    mov si, word ptr [bx + 0x14]
    {load} sub di, di

.Lruntime_1243:
    mov dx, word ptr [si]
    {load} cmp ax, dx
    jbe .Lruntime_1263
    {load} sub di, dx
    cmc
    {load} sbb cx, cx
    {load} and di, cx
    {load} add di, dx
    lea dx, [bx + 0x10]
    mov si, word ptr [si + 4]
    {load} cmp si, dx
    jne .Lruntime_1243
    mov word ptr [bx + 0xa], di

.Lruntime_125f:
    {load} sub ax, ax
    jmp .Lruntime_12ae

.Lruntime_1263:
    {load} sub dx, ax
    mov word ptr [bx + 8], di
    inc word ptr [bx + 0xc]
    mov cx, word ptr [si + 4]
    cmp dx, 6
    jb .Lruntime_1291
    {load} mov di, si
    {load} add di, ax
    mov word ptr [bx + 6], di
    mov word ptr [di], dx
    mov word ptr [si], ax
    mov bx, word ptr [si + 2]
    mov word ptr [di + 2], bx
    mov word ptr [di + 4], cx
    mov word ptr [bx + 4], di
    {load} mov bx, cx
    mov word ptr [bx + 2], di
    jmp .Lruntime_12a6

.Lruntime_1291:
    dec word ptr [bx + 0xe]
    {load} mov ax, si
    {load} mov di, cx
    mov si, word ptr [si + 2]
    mov word ptr [si + 4], di
    mov word ptr [di + 2], si
    mov word ptr [bx + 6], si
    {load} mov si, ax

.Lruntime_12a6:
    or word ptr [si], 1
    {load} mov ax, si
    {noimm8s} add ax, 2

.Lruntime_12ae:
    pop ds
    pop cx
    pop di
    pop si
    ret

.Lruntime_12b3:
    jmp .Lruntime_13ba

release_heap_block:
    push si
    push di
    push cx
    push ds
    mov ds, dx
    {load} or ax, ax
    je .Lruntime_12b3
    {load} mov si, ax
    sub si, 2
    mov ax, word ptr [si]
    test al, 1
    je .Lruntime_12b3
    and al, 0xfe
    {load} mov di, si
    {load} add di, ax
    test word ptr [di], 1
    jne .Lruntime_12f6
    cmp di, word ptr [bx + 6]
    jne .Lruntime_12df
    mov word ptr [bx + 6], si

.Lruntime_12df:
    add ax, word ptr [di]
    mov word ptr [si], ax
    push bx
    mov bx, word ptr [di + 2]
    mov di, word ptr [di + 4]
    mov word ptr [bx + 4], di
    mov word ptr [di + 2], bx
    pop bx
    dec word ptr [bx + 0xe]
    jmp .Lruntime_1372

.Lruntime_12f6:
    mov word ptr [si], ax
    mov di, word ptr [bx + 6]
    {load} cmp si, di
    jae .Lruntime_130d
    cmp si, word ptr [di + 2]
    ja .Lruntime_1372
    mov di, word ptr [bx + 0x14]
    {load} cmp si, di
    jb .Lruntime_1372
    jmp .Lruntime_131c

.Lruntime_130d:
    mov di, word ptr [di + 4]
    {load} cmp si, di
    jb .Lruntime_1372
    lea di, [bx + 0x10]
    cmp si, word ptr [bx + 0x12]
    ja .Lruntime_1372

.Lruntime_131c:
    {load} sub dx, dx
    mov ax, word ptr [bx + 0xc]
    mov cx, word ptr [bx + 0xe]
    inc cx
    div cx
    dec cx
    {load} cmp ax, cx
    jae .Lruntime_1351
    mov dx, word ptr [bx + 0xc]
    {load} sub dx, cx
    {load} add ax, ax
    {load} cmp dx, cx
    ja .Lruntime_1339
    {load} sub ax, ax

.Lruntime_1339:
    {load} mov di, si
    add di, word ptr [si]

.Lruntime_133d:
    mov dx, word ptr [di]
    test dl, 1
    je .Lruntime_1372
    cmp dx, -1
    je .Lruntime_1351
    and dl, 0xfe
    {load} add di, dx
    dec ax
    jne .Lruntime_133d

.Lruntime_1351:
    mov di, word ptr [bx + 6]
    {load} cmp si, di
    jae .Lruntime_135b
    mov di, word ptr [bx + 0x14]

.Lruntime_135b:
    {load} cmp si, di
    jb .Lruntime_1372
    mov di, word ptr [di + 4]
    {load} cmp si, di
    jb .Lruntime_1372
    mov di, word ptr [di + 4]
    {load} cmp si, di
    jb .Lruntime_1372
    mov di, word ptr [di + 4]
    jmp .Lruntime_135b

.Lruntime_1372:
    mov dx, word ptr [di + 2]
    mov cx, word ptr [si]
    xchg di, dx
    {load} mov ax, di
    add ax, word ptr [di]
    {load} cmp ax, si
    jne .Lruntime_1391
    add cx, word ptr [di]
    mov word ptr [di], cx
    cmp si, word ptr [bx + 6]
    jne .Lruntime_138d
    mov word ptr [bx + 6], di

.Lruntime_138d:
    {load} mov si, di
    jmp .Lruntime_13a2

.Lruntime_1391:
    inc word ptr [bx + 0xe]
    mov word ptr [si + 4], dx
    mov word ptr [si + 2], di
    mov word ptr [di + 4], si
    {load} mov di, dx
    mov word ptr [di + 2], si

.Lruntime_13a2:
    dec word ptr [bx + 0xc]
    cmp si, word ptr [bx + 6]
    jae .Lruntime_13b2
    cmp cx, word ptr [bx + 8]
    jbe .Lruntime_13b2
    mov word ptr [bx + 8], cx

.Lruntime_13b2:
    cmp cx, word ptr [bx + 0xa]
    jbe .Lruntime_13ba
    mov word ptr [bx + 0xa], cx

.Lruntime_13ba:
    pop ds
    pop cx
    pop di
    pop si
    ret

register_heap_region:
    push bx
    push si
    push di
    {store} mov si, ax
    mov bx, word ptr [heap_region_cursor]
    {store} xor di, di
    jmp .Lruntime_13d5

.Lruntime_13cc:
    {store} cmp si, bx
    jb .Lruntime_13d9
    {store} mov di, bx
    mov bx, word ptr [bx + 4]

.Lruntime_13d5:
    test bx, bx
    jne .Lruntime_13cc

.Lruntime_13d9:
    mov word ptr [si + 2], di
    mov word ptr [si + 4], bx
    test di, di
    je .Lruntime_13f0
    mov word ptr [di + 4], si
    add di, word ptr [di]
    lea ax, [si + 6]
    mov word ptr [di + 2], ax
    jmp .Lruntime_13f8

.Lruntime_13f0:
    mov word ptr [heap_first_region], si
    mov word ptr [heap_region_cursor], si

.Lruntime_13f8:
    test bx, bx
    je .Lruntime_1402
    mov word ptr [bx + 2], si
    add bx, 6

.Lruntime_1402:
    mov di, word ptr [si]
    add si, 6
    sub di, 6
    mov word ptr [si], di
    cmp si, word ptr [heap_region_threshold]
    ja .Lruntime_141c
    cmp di, word ptr [heap_free_watermark]
    jbe .Lruntime_141c
    mov word ptr [heap_free_watermark], di

.Lruntime_141c:
    {store} add di, si
    mov word ptr [di], 0xffff
    {store} mov ax, si
    mov word ptr [di + 2], bx
    pop di
    pop si
    pop bx
    ret

heap_end_at_program_break:
    push bx
    cmp word ptr [heap_first_region], 0
    je .Lruntime_1448
    mov bx, word ptr [heap_last_block]
    mov ax, word ptr [bx]
    {store} add ax, bx
    {noimm8s} add ax, 4
    cmp ax, word ptr [current_break]
    jne .Lruntime_1448
    mov ax, word ptr [bx]
    jmp .Lruntime_144a

.Lruntime_1448:
    {store} xor ax, ax

.Lruntime_144a:
    pop bx
    ret

grow_near_heap:
    push bx
    push cx
    push dx
    push si
    push di
    {store} mov dx, ax
    cmp word ptr [heap_enabled], 0
    jne .Lruntime_145f

.Lruntime_145a:
    {store} xor ax, ax
    jmp .Lruntime_151a

.Lruntime_145f:
    cmp word ptr [current_break], -2
    je .Lruntime_145a
    inc dx
    and dl, 0xfe
    test dx, dx
    je .Lruntime_145a
    call heap_end_at_program_break
    {store} sub dx, ax
    {store} mov ax, dx
    {noimm8s} add ax, 0x10
    {store} cmp ax, dx
    jb .Lruntime_145a
    {store} mov dx, ax
    cmp ax, word ptr [heap_growth_minimum]
    jae .Lruntime_148b
    mov dx, word ptr [heap_growth_minimum]
    and dl, 0xfe

.Lruntime_148b:
    add dx, word ptr [current_break]
    cmp dx, word ptr [current_break]
    jae .Lruntime_1498
    mov dx, 0xfffe

.Lruntime_1498:
    {store} mov ax, dx
    call set_program_break
    {store} mov bx, ax
    {noimm8s} cmp ax, 0xffff
    je .Lruntime_145a
    {store} mov si, ax
    {noimm8s} cmp ax, 0xfff8
    ja .Lruntime_145a
    {store} cmp dx, ax
    jbe .Lruntime_145a
    {store} sub dx, ax
    {store} mov cx, dx
    sub cx, 4
    {store} cmp cx, dx
    ja .Lruntime_145a
    {store} mov ax, cx
    cmp word ptr [heap_first_region], 0
    je .Lruntime_14ee
    mov di, word ptr [heap_first_region]
    {store} mov dx, di
    add dx, word ptr [di]
    {store} mov di, dx
    lea dx, [bx - 4]
    {store} cmp dx, di
    jne .Lruntime_14ee
    mov si, word ptr [heap_first_region]
    {noimm8s} add ax, 4
    add word ptr [si], ax
    {store} mov si, dx
    {store} add si, ax
    mov word ptr [si], 0xffff
    {store} mov bx, dx
    mov word ptr [si + 2], 0
    jmp .Lruntime_1503

.Lruntime_14ee:
    {noimm8s} cmp ax, 0xc
    jae .Lruntime_14f6
    jmp .Lruntime_145a

.Lruntime_14f6:
    mov word ptr [si], ax
    {store} mov ax, si
    call register_heap_region
    {store} mov si, ax
    {store} mov bx, ax
    mov ax, word ptr [si]

.Lruntime_1503:
    or al, 1
    mov word ptr [bx], ax
    mov word ptr [heap_search_limit], 0xffff
    lea ax, [bx + 2]
    inc word ptr [heap_growth_count]
    call free_near_heap
    mov ax, 1

.Lruntime_151a:
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret

heap_growth_unavailable:
    {store} xor ax, ax
    ret

stack_initializer_alignment:
    .zero 1

initialize_stack_segment:
    mov word ptr [saved_stack_segment], ss
    ret

check_stack_space:
    {load} cmp ax, sp
    jae .Lruntime_1540
    {load} sub ax, sp
    neg ax
    cmp ax, word ptr [stack_low]
    ja .Lruntime_153f
    mov ax, ss
    cmp ax, word ptr [saved_stack_segment]
    je .Lruntime_1540

.Lruntime_153f:
    ret

.Lruntime_1540:
    push cs
    pop dx
    mov ax, OFFSET FLAT:stack_overflow_message_offset
    mov bx, 1
    jmp terminate_with_message

stack_overflow_message:
    .asciz "Stack Overflow!\r\n"

find_last_cstr_character:
    push cx
    push di
    push es
    {store} mov di, ax
    mov ax, ds
    mov es, ax
    mov cx, 0xffff
    {store} xor al, al
    repne scasb
    not cx
    dec di
    {store} mov al, dl
    std
    repne scasb
    cld
    jne .Lruntime_157b
    {store} mov cx, di
    inc cx

.Lruntime_157b:
    {store} mov ax, cx
    pop es
    pop di
    pop cx
    ret

open_file_handle:
    push bx
    push bp
    {store} mov bp, sp
    lea bx, [bp + 0xa]
    add bx, 2
    mov ax, word ptr [bx - 2]
    push ax
    {store} xor ax, ax
    push ax
    push word ptr [bp + 8]
    push word ptr [bp + 6]
    call open_file_with_flags
    add sp, 8
    pop bp
    pop bx
    ret

open_file_with_flags:
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 4
    mov si, word ptr [bp + 0xe]

.Lruntime_15af:
    cmp byte ptr [si], 0x20
    jne .Lruntime_15b7
    inc si
    jmp .Lruntime_15af

.Lruntime_15b7:
    mov ax, word ptr [bp + 0x10]
    and al, 0x83
    {store} xor ah, ah
    mov word ptr [bp - 4], ax
    mov al, byte ptr [bp - 4]
    {store} mov dx, si
    or al, byte ptr [bp + 0x12]
    mov di, 0xffff
    mov ah, 0x3d
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    {store} mov cx, ax
    test dx, dx
    jg .Lruntime_15dc
    jne .Lruntime_15de

.Lruntime_15dc:
    {store} mov di, ax

.Lruntime_15de:
    test byte ptr [bp + 0x10], 3
    je .Lruntime_163a
    cmp di, -1
    je .Lruntime_163a
    {store} mov ax, di
    call is_character_device
    test ax, ax
    jne .Lruntime_163a
    test byte ptr [bp + 0x11], 4
    je .Lruntime_160f
    {store} mov bx, di
    mov ah, 0x3e
    int 0x21
    {store} sbb dx, dx
    call get_errno_address
    {store} mov si, ax
    mov ax, 0xffff
    mov word ptr [si], 7
    jmp .Lruntime_16fe

.Lruntime_160f:
    test byte ptr [bp + 0x10], 0x40
    je .Lruntime_163a
    lea dx, [bp - 2]
    {store} mov bx, di
    {store} xor cx, cx
    mov ah, 0x40
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    {store} mov cx, ax
    test dx, dx
    jge .Lruntime_163a
    {store} mov bx, di
    mov ah, 0x3e
    int 0x21
    {store} sbb dx, dx

.Lruntime_1632:
    {store} mov ax, cx

.Lruntime_1634:
    call set_dos_error
    jmp .Lruntime_16fe

.Lruntime_163a:
    cmp di, -1
    jne .Lruntime_169e
    test byte ptr [bp + 0x10], 0x20
    je .Lruntime_1632
    cmp cx, 2
    jne .Lruntime_1632
    lea bx, [bp + 0x14]
    {store} add bx, cx
    mov ax, word ptr [bx - 2]
    test ax, ax
    jne .Lruntime_1659
    mov ax, 0x180

.Lruntime_1659:
    xor ax, word ptr [dgroup_word_037c]
    {store} xor cx, cx
    test al, 0x80
    jne .Lruntime_1666
    mov cx, 1

.Lruntime_1666:
    {store} mov dx, si
    {store} xor ch, ch
    mov ah, 0x3c
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    {store} mov cx, ax
    test dx, dx
    jl .Lruntime_1634
    mov ah, 0x3e
    int 0x21
    {store} sbb dx, dx
    {store} mov di, ax
    {store} mov cx, ax
    test dx, dx
    jl .Lruntime_1634
    mov al, byte ptr [bp - 4]
    {store} mov dx, si
    or al, byte ptr [bp + 0x12]
    mov ah, 0x3d
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    {store} mov cx, ax
    test dx, dx
    jl .Lruntime_1634
    {store} mov di, ax

.Lruntime_169e:
    {store} mov ax, di
    call get_handle_mode
    and al, 0x3c
    {store} mov dx, ax
    {store} mov ax, di
    call is_character_device
    test ax, ax
    je .Lruntime_16b3
    or dh, 0x20

.Lruntime_16b3:
    and byte ptr [bp - 4], 0x7f
    cmp word ptr [bp - 4], 2
    jne .Lruntime_16c0
    or dl, 3

.Lruntime_16c0:
    cmp word ptr [bp - 4], 0
    jne .Lruntime_16c9
    or dl, 1

.Lruntime_16c9:
    cmp word ptr [bp - 4], 1
    jne .Lruntime_16d2
    or dl, 2

.Lruntime_16d2:
    test byte ptr [bp + 0x10], 0x10
    je .Lruntime_16db
    or dl, 0x80

.Lruntime_16db:
    {store} mov ax, dx
    or al, 0x40
    test byte ptr [bp + 0x11], 3
    je .Lruntime_16ed
    test byte ptr [bp + 0x11], 2
    je .Lruntime_16f7
    jmp .Lruntime_16f5

.Lruntime_16ed:
    cmp word ptr [dgroup_word_0337], 0x200
    jne .Lruntime_16f7

.Lruntime_16f5:
    {store} mov dx, ax

.Lruntime_16f7:
    {store} mov ax, di
    call set_handle_mode
    {store} mov ax, di

.Lruntime_16fe:
    {store} mov sp, bp
    pop bp
    pop di

finish_open_file:
    pop si
    pop dx
    pop cx
    pop bx
    ret

set_handle_binary:
    push bx
    push cx
    push dx
    push si
    push bp
    {store} mov bp, sp
    sub sp, 2
    {store} mov si, ax
    call get_handle_mode
    or al, 0x40
    {store} mov bx, ax
    {store} mov ax, si
    {store} mov dx, bx
    call set_handle_mode
    test bh, 0x20
    je .Lruntime_1757
    {store} mov bx, si
    mov ax, 0x4400
    int 0x21
    {store} sbb cx, cx
    {store} mov ax, dx
    mov word ptr [bp - 2], dx
    test cx, cx
    jge .Lruntime_173d

.Lruntime_1738:
    call set_dos_error
    jmp .Lruntime_1759

.Lruntime_173d:
    mov dl, byte ptr [bp - 2]
    {store} mov bx, si
    or dl, 0x20
    {store} xor dh, dh
    mov ax, 0x4401
    int 0x21
    {store} sbb cx, cx
    {store} mov ax, dx
    mov word ptr [bp - 2], dx
    test cx, cx
    jl .Lruntime_1738

.Lruntime_1757:
    {store} xor ax, ax

.Lruntime_1759:
    {store} mov sp, bp
    pop bp
    jmp finish_open_file

read_file_handle:
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 0xa
    push ax
    push dx
    {store} mov cx, bx
    call get_handle_mode
    {store} mov dx, ax
    mov word ptr [bp - 4], ax
    test ax, ax
    jne .Lruntime_1786
    call get_errno_address
    {store} mov bx, ax
    mov ax, 0xffff
    mov word ptr [bx], 4
    jmp .Lruntime_1837

.Lruntime_1786:
    test al, 1
    jne .Lruntime_1799
    call get_errno_address
    {store} mov bx, ax
    mov ax, 0xffff
    mov word ptr [bx], 6
    jmp .Lruntime_1837

.Lruntime_1799:
    test al, 0x40
    je .Lruntime_17ba
    mov bx, word ptr [bp - 0xc]
    mov dx, word ptr [bp - 0xe]
    mov ah, 0x3f
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    mov word ptr [bp - 8], ax
    {store} mov di, ax
    test dx, dx
    jge .Lruntime_180e

.Lruntime_17b4:
    call set_dos_error
    {disp16} jmp .Lruntime_1837

.Lruntime_17ba:
    mov word ptr [bp - 0xa], bx
    {store} xor di, di

.Lruntime_17bf:
    mov bx, word ptr [bp - 0xc]
    mov dx, word ptr [bp - 0xe]
    mov cx, word ptr [bp - 0xa]
    mov ah, 0x3f
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    mov word ptr [bp - 8], ax
    mov word ptr [bp - 6], ax
    test dx, dx
    jl .Lruntime_17b4
    test ax, ax
    je .Lruntime_1835
    mov si, word ptr [bp - 0xe]
    {store} xor dx, dx
    {store} mov cx, si
    {store} xor ax, ax
    add cx, word ptr [bp - 8]
    {store} mov bx, si
    mov word ptr [bp - 2], cx
    jmp .Lruntime_181e

.Lruntime_17f1:
    cmp byte ptr [bx], 0x1a
    jne .Lruntime_1810
    mov ax, word ptr [bp - 0xc]
    {store} mov bx, dx
    {store} xor cx, cx
    mov dx, 1
    sub bx, word ptr [bp - 6]
    {store} sbb cx, cx
    add bx, 1
    adc cx, 0
    call seek_file_handle

.Lruntime_180e:
    jmp .Lruntime_1835

.Lruntime_1810:
    cmp byte ptr [bx], 0xd
    je .Lruntime_181c
    inc di
    mov cl, byte ptr [bx]
    inc ax
    mov byte ptr [si], cl
    inc si

.Lruntime_181c:
    inc bx
    inc dx

.Lruntime_181e:
    cmp bx, word ptr [bp - 2]
    jb .Lruntime_17f1
    mov word ptr [bp - 0xe], si
    sub word ptr [bp - 0xa], ax
    test byte ptr [bp - 3], 0x20
    jne .Lruntime_1835
    cmp word ptr [bp - 0xa], 0
    jne .Lruntime_17bf

.Lruntime_1835:
    {store} mov ax, di

.Lruntime_1837:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop cx
    ret

close_file_handle:
    push bx
    push cx
    push dx
    {store} mov cx, ax
    {store} mov bx, ax
    mov ah, 0x3e
    int 0x21
    {store} sbb dx, dx
    test dx, dx
    jg .Lruntime_1851
    jne .Lruntime_185c

.Lruntime_1851:
    {store} mov ax, cx
    {store} xor dx, dx
    call set_handle_mode
    {store} xor ax, ax
    jmp .Lruntime_1868

.Lruntime_185c:
    call get_errno_address
    {store} mov bx, ax
    mov ax, 0xffff
    mov word ptr [bx], 4

.Lruntime_1868:
    pop dx
    pop cx
    pop bx
    ret

seek_file_handle:
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 4
    {store} mov si, bx
    {store} mov di, ax
    {store} mov ax, dx
    {store} mov dx, si
    {store} mov bx, di
    lea di, [bp - 4]
    mov ah, 0x42
    int 0x21
    mov word ptr ss:[di], ax
    mov word ptr ss:[di + 2], dx
    rcl dx, 1
    ror dx, 1
    {store} mov cx, ax
    test dx, dx
    jge .Lruntime_18a0
    call set_dos_error
    mov ax, 0xffff
    {store} mov dx, ax
    jmp .Lruntime_18a6

.Lruntime_18a0:
    mov ax, word ptr [bp - 4]
    mov dx, word ptr [bp - 2]

.Lruntime_18a6:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    ret

signed_long_divide:
    {load} or dx, dx
    js .Lruntime_18ca
    {load} or cx, cx
    js .Lruntime_18b8
    call unsigned_long_divide
    ret

.Lruntime_18b8:
    neg cx
    neg bx
    sbb cx, 0
    call unsigned_long_divide
    neg dx
    neg ax
    sbb dx, 0
    ret

.Lruntime_18ca:
    neg dx
    neg ax
    sbb dx, 0
    {load} or cx, cx
    jns .Lruntime_18e7
    neg cx
    neg bx
    sbb cx, 0
    call unsigned_long_divide
    neg cx
    neg bx
    sbb cx, 0
    ret

.Lruntime_18e7:
    call unsigned_long_divide
    neg cx
    neg bx
    sbb cx, 0
    neg dx
    neg ax
    sbb dx, 0
    ret

unsigned_long_divide:
    {load} or cx, cx
    jne .Lruntime_1919
    dec bx
    je .Lruntime_1918
    inc bx
    je .Lruntime_1933
    {load} cmp bx, dx
    ja .Lruntime_1910
    {load} mov cx, ax
    {load} mov ax, dx
    {load} sub dx, dx
    div bx
    xchg cx, ax

.Lruntime_1910:
    div bx
    {load} mov bx, dx
    {load} mov dx, cx
    {load} sub cx, cx

.Lruntime_1918:
    ret

.Lruntime_1919:
    {load} cmp cx, dx
    jb .Lruntime_1937
    jne .Lruntime_192f
    {load} cmp bx, ax
    ja .Lruntime_192f
    {load} sub ax, bx
    {load} mov bx, ax
    {load} sub cx, cx
    {load} sub dx, dx
    mov ax, 1
    ret

.Lruntime_192f:
    {load} sub cx, cx
    {load} sub bx, bx

.Lruntime_1933:
    xchg bx, ax
    xchg cx, dx
    ret

.Lruntime_1937:
    push bp
    push si
    push di
    {load} sub si, si
    {load} mov di, si
    {load} mov bp, si

.Lruntime_1940:
    {load} add bx, bx
    {load} adc cx, cx
    jb .Lruntime_1959
    inc bp
    {load} cmp cx, dx
    jb .Lruntime_1940
    ja .Lruntime_1951
    {load} cmp bx, ax
    jbe .Lruntime_1940

.Lruntime_1951:
    clc

.Lruntime_1952:
    {load} adc si, si
    {load} adc di, di
    dec bp
    js .Lruntime_197b

.Lruntime_1959:
    rcr cx, 1
    rcr bx, 1
    {load} sub ax, bx
    {load} sbb dx, cx
    cmc
    jb .Lruntime_1952

.Lruntime_1964:
    {load} add si, si
    {load} adc di, di
    dec bp
    js .Lruntime_1977
    shr cx, 1
    rcr bx, 1
    {load} add ax, bx
    {load} adc dx, cx
    jae .Lruntime_1964
    jmp .Lruntime_1952

.Lruntime_1977:
    {load} add ax, bx
    {load} adc dx, cx

.Lruntime_197b:
    {load} mov bx, ax
    {load} mov cx, dx
    {load} mov ax, si
    {load} mov dx, di
    pop di
    pop si
    pop bp
    ret

copy_cstr_return_end:
    push bx
    push si
    {store} mov bx, ax
    {store} mov si, dx

.Lruntime_198d:
    mov al, byte ptr [si]
    mov byte ptr [bx], al
    test al, al
    je .Lruntime_1999
    inc si
    inc bx
    jmp .Lruntime_198d

.Lruntime_1999:
    {store} mov ax, bx
    pop si
    pop bx
    ret

make_temporary_file:
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 6
    {store} mov si, ax
    mov word ptr [bp - 6], bx
    mov word ptr [bp - 4], cx
    test dx, dx
    jne .Lruntime_19b6
    mov dx, word ptr [environ_pointer]

.Lruntime_19b6:
    mov word ptr [bp - 2], 0
    test dx, dx
    je .Lruntime_19d3
    {store} mov bx, dx
    jmp .Lruntime_19ce

.Lruntime_19c3:
    mov ax, word ptr [bx]
    call cstr_length
    inc ax
    add word ptr [bp - 2], ax
    inc bx
    inc bx

.Lruntime_19ce:
    cmp word ptr [bx], 0
    jne .Lruntime_19c3

.Lruntime_19d3:
    inc word ptr [bp - 2]
    cmp word ptr [bp + 0xc], 0
    je .Lruntime_19e7
    mov ax, word ptr [si]
    call cstr_length
    {noimm8s} add ax, 3
    add word ptr [bp - 2], ax

.Lruntime_19e7:
    mov di, word ptr [heap_growth_minimum]
    mov word ptr [heap_growth_minimum], 0x10
    add word ptr [bp - 2], 0xf
    mov ax, word ptr [bp - 2]
    call allocate_near_heap
    test ax, ax
    jne .Lruntime_1a27
    mov ax, word ptr [bp - 2]
    call allocate_near_heap
    {store} mov bx, ax
    test ax, ax
    jne .Lruntime_1a29
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], 5
    call get_doserrno_address
    {store} mov bx, ax
    mov word ptr [bx], 8
    mov word ptr [heap_growth_minimum], di

.Lruntime_1a21:
    mov ax, 0xffff
    jmp .Lruntime_1ac4

.Lruntime_1a27:
    {store} mov bx, ax

.Lruntime_1a29:
    mov word ptr [heap_growth_minimum], di
    mov di, word ptr [bp - 6]
    mov word ptr [di], bx
    add bx, 0xf
    and bl, 0xf0
    mov ax, ds
    mov cl, 4
    {store} mov di, bx
    shr di, cl
    {store} mov cx, di
    {store} add cx, ax
    mov di, word ptr [bp + 8]
    mov word ptr [di], cx
    mov di, word ptr [bp - 4]
    mov word ptr [di], bx
    test dx, dx
    je .Lruntime_1a67
    {store} mov di, dx
    jmp .Lruntime_1a62

.Lruntime_1a56:
    mov dx, word ptr [di]
    {store} mov ax, bx
    call copy_cstr_return_end
    {store} mov bx, ax
    inc bx
    inc di
    inc di

.Lruntime_1a62:
    cmp word ptr [di], 0
    jne .Lruntime_1a56

.Lruntime_1a67:
    mov byte ptr [bx], 0
    inc bx
    cmp word ptr [bp + 0xc], 0
    je .Lruntime_1a79
    mov dx, word ptr [si]
    lea ax, [bx + 2]
    call cstr_copy

.Lruntime_1a79:
    {store} xor dx, dx
    cmp word ptr [si], 0
    je .Lruntime_1a94
    jmp .Lruntime_1a8c

.Lruntime_1a82:
    test dx, dx
    je .Lruntime_1a87
    inc dx

.Lruntime_1a87:
    call cstr_length
    {store} add dx, ax

.Lruntime_1a8c:
    inc si
    inc si
    mov ax, word ptr [si]
    test ax, ax
    jne .Lruntime_1a82

.Lruntime_1a94:
    cmp dx, 0x7e
    jbe .Lruntime_1ab6
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], 2
    call get_doserrno_address
    {store} mov bx, ax
    mov word ptr [bx], 0xa
    mov bx, word ptr [bp - 6]
    mov ax, word ptr [bx]
    call free_near_heap
    jmp .Lruntime_1a21

.Lruntime_1ab6:
    mov bx, word ptr [bp + 0xa]
    mov word ptr [bx], 0x90
    mov cl, 4
    mov ax, word ptr [bp - 2]
    shr ax, cl

.Lruntime_1ac4:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    ret 6

build_exec_command_tail:
    push si
    push di
    push bp
    {store} mov bp, sp
    push ax
    {store} mov si, dx
    mov word ptr [bp - 2], bx
    test cx, cx
    jne .Lruntime_1adc
    inc bx

.Lruntime_1adc:
    cmp word ptr [si], 0
    je .Lruntime_1b02
    inc si
    inc si
    cmp word ptr [si], 0
    je .Lruntime_1b02

.Lruntime_1ae8:
    mov dx, word ptr [si]
    {store} mov ax, bx
    call copy_cstr_return_end
    {store} mov di, ax
    {store} mov bx, ax
    inc si
    inc si
    cmp word ptr [si], 0
    je .Lruntime_1b02
    mov byte ptr [di], 0x20
    lea bx, [di + 1]
    jmp .Lruntime_1ae8

.Lruntime_1b02:
    test cx, cx
    je .Lruntime_1b0b
    mov byte ptr [bx], 0
    jmp .Lruntime_1b1a

.Lruntime_1b0b:
    mov byte ptr [bx], 0xd
    {store} mov dl, bl
    sub dl, byte ptr [bp - 2]
    dec dl
    mov bx, word ptr [bp - 2]
    mov byte ptr [bx], dl

.Lruntime_1b1a:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    ret

exec_overlay_helper:
    exec_error_path exec_overlay_helper, exec_overlay_success, exec_overlay_errors

exec_overlay_success:
    mov si, OFFSET FLAT:exec_overlay_stack_segment_offset
    nop
    lodsw
    {load} mov dx, ax
    lodsw
    mov ss, dx
    {load} mov sp, ax
    lodsw
    push ax
    lodsw
    push ax
    push es
    pop ds
    retf

# The caller writes SS, SP, target CS and target IP after copying.
exec_overlay_stack_segment:
    .word 0
exec_overlay_stack_pointer:
    .word 0
exec_overlay_entry_segment:
    .word 0
exec_overlay_entry_offset:
    .word 0

exec_program_helper:
    exec_error_path exec_program_helper, exec_program_success, exec_program_errors

exec_program_success:
    mov bx, cs
    mov ax, es
    {load} sub bx, ax
    cmp bx, 0x1000
    jbe .Lruntime_1c44
    mov bx, 0x1000

.Lruntime_1c44:
    mov cl, 4
    shl bx, cl
    dec bx
    dec bx
    mov word ptr es:[bx], 0
    mov ss, ax
    {load} mov sp, bx
    push es
    mov ax, 0x100
    push ax
    push es
    pop ds
    {load} mov ax, bp
    retf

transfer_to_exec_helper:
    {load} mov bp, sp
    mov ax, ss
    mov ds, ax
    mov ax, word ptr [psp_segment]
    mov es, ax
    {load} xor al, al
    mov di, 0x5c
    mov cx, 0x24
    rep stosb
    mov si, word ptr [bp + 6]
    mov cl, byte ptr [si]
    inc cx
    inc cx
    cmp cx, 0x80
    jbe .Lruntime_1c82
    mov cx, 0x80

.Lruntime_1c82:
    rep movsb
    push ds
    mov ax, es
    mov ds, ax
    mov dx, 0x80
    mov ah, 0x1a
    int 0x21
    mov di, 0x5c
    mov si, 0x81
    mov al, 1
    mov ah, 0x29
    int 0x21
    cmp al, 0xff
    je .Lruntime_1ca2
    {load} xor al, al

.Lruntime_1ca2:
    {load} mov bl, al
    mov di, 0x6c
    mov al, 1
    mov ah, 0x29
    int 0x21
    cmp al, 0xff
    je .Lruntime_1cb3
    {load} xor al, al

.Lruntime_1cb3:
    {load} mov bh, al
    pop ds
    mov ax, ds
    mov es, ax
    mov di, word ptr [bp + 4]
    {load} xor cx, cx
    not cx
    {load} xor al, al
    repne scasb
    not cx
    mov word ptr [exec_parameter_size], cx
    {load} mov dx, cx
    add dx, 0xf
    mov cl, 4
    shr dx, cl
    mov es, word ptr [psp_segment]
    mov ax, word ptr es:[exec_psp_memory_limit]
    {load} sub ax, dx
    {noimm8s} sub ax, 0x13
    mov es, ax
    mov word ptr [exec_jump_segment], ax
    {load} xor di, di
    cmp word ptr [bp + 8], 0
    je choose_exec_program_helper
    mov si, OFFSET FLAT:exec_overlay_helper_offset
    mov cx, OFFSET FLAT:exec_overlay_helper_size
    jmp copy_selected_exec_helper

choose_exec_program_helper:
    mov si, OFFSET FLAT:exec_program_helper_offset
    mov cx, OFFSET FLAT:exec_program_helper_size

copy_selected_exec_helper:
    push ds
    mov ax, cs
    mov ds, ax
    rep movsb
    pop ds
    mov di, 0x130
    mov si, word ptr [bp + 4]
    mov cx, word ptr [exec_parameter_size]
    rep movsb
    mov cx, word ptr [psp_segment]
    add cx, 0x10
    cmp word ptr [bp + 8], 0
    je close_overlay_and_transfer
    mov ax, word ptr [bp + 0xa]
    {load} add ax, cx
    mov word ptr es:[exec_overlay_stack_segment_offset], ax
    mov ax, word ptr [bp + 0xc]
    mov word ptr es:[exec_overlay_stack_pointer_offset], ax
    mov ax, word ptr [bp + 0xe]
    {load} add ax, cx
    mov word ptr es:[exec_overlay_entry_segment_offset], ax
    mov ax, word ptr [bp + 0x10]
    mov word ptr es:[exec_overlay_entry_offset_offset], ax

close_overlay_and_transfer:
.att_syntax prefix
    lcall *close_overlay_file
.intel_syntax noprefix
    {load} mov bp, bx
    mov ax, es
    mov dx, 0x130
    mov ss, ax
    {load} mov sp, dx
    mov es, word ptr [psp_segment]
    mov bx, 0x100
    mov word ptr es:[bx], cx
    mov word ptr es:[bx + 2], cx
    mov ax, 0x4b03
.att_syntax prefix
    ljmp *exec_jump_offset
.intel_syntax noprefix

call_interrupt_with_segments:
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 0x14
    push ax
    {store} mov si, dx
    {store} mov di, cx
    mov ax, word ptr [si]
    mov word ptr [bp - 0x14], ax
    mov ax, word ptr [si + 2]
    mov word ptr [bp - 0x12], ax
    mov ax, word ptr [si + 4]
    mov word ptr [bp - 0x10], ax
    mov ax, word ptr [si + 6]
    mov word ptr [bp - 0xe], ax
    mov ax, word ptr [si + 8]
    mov word ptr [bp - 0xa], ax
    mov ax, word ptr [si + 0xa]
    mov word ptr [bp - 8], ax
    mov ax, word ptr [di + 6]
    mov word ptr [bp - 6], ax
    mov ax, word ptr [di]
    lea dx, [bp - 0x14]
    mov word ptr [bp - 4], ax
    mov ax, word ptr [bp - 0x16]
    call dispatch_interrupt_from_data_segment
    mov ax, word ptr [bp - 0x14]
    mov word ptr [bx], ax
    mov ax, word ptr [bp - 0x12]
    mov word ptr [bx + 2], ax
    mov ax, word ptr [bp - 0x10]
    mov word ptr [bx + 4], ax
    mov ax, word ptr [bp - 0xe]
    mov word ptr [bx + 6], ax
    mov ax, word ptr [bp - 0xa]
    mov word ptr [bx + 8], ax
    mov ax, word ptr [bp - 8]
    mov word ptr [bx + 0xa], ax
    mov ax, word ptr [bp - 2]
    and al, 1
    {store} xor ah, ah
    mov word ptr [bx + 0xc], ax
    mov ax, word ptr [bp - 6]
    mov word ptr [di + 6], ax
    mov ax, word ptr [bp - 4]
    mov word ptr [di], ax
    mov ax, word ptr [bp - 0x14]
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    ret

int86:
    push cx
    push bp
    {store} mov bp, sp
    sub sp, 8
    {store} mov cx, ax
    lea ax, [bp - 8]
    call segread
    {store} mov ax, cx
    lea cx, [bp - 8]
    call call_interrupt_with_segments
    {store} mov sp, bp
    pop bp
    pop cx
    ret

copy_far_memory:
    push si
    push di
    push es
    push bp
    {store} mov bp, sp
    {store} mov si, dx
    mov es, bx
    {store} mov di, cx
    mov cx, word ptr [bp + 0xa]
    push ds
    mov ds, ax
    shr cx, 1
    repne movsw
    {store} adc cx, cx
    repne movsb
    pop ds
    pop bp
    pop es
    pop di
    pop si
    ret 2

get_exec_hook:
    mov ax, word ptr [exec_routine_pointer]
    ret

initialize_streams:
    push bx
    push si
    and byte ptr [stderr_status_flags], 0xf8
    mov si, static_stdio_streams
    or byte ptr [stderr_status_flags], 4
    jmp .Lruntime_1e50

.Lruntime_1e39:
    mov ax, 4
    call allocate_near_heap
    {store} mov bx, ax
    mov word ptr [bx + 2], si
    mov ax, word ptr [active_stream_list]
    mov word ptr [bx], ax
    add si, 0xe
    mov word ptr [active_stream_list], bx

.Lruntime_1e50:
    cmp word ptr [si + 6], 0
    jne .Lruntime_1e39
    mov word ptr [closed_stream_list], 0
    pop si
    pop bx
    ret

finalize_streams:
    {store} xor ax, ax
    call close_stream_range
    jmp free_closed_streams

fcloseall:
    mov ax, 5

close_stream_range:
    push bx
    push cx
    push dx
    push si
    push di
    mov dx, 0xe
    imul dx
    mov di, static_stdio_streams
    mov bx, word ptr [active_stream_list]
    {store} xor cx, cx
    {store} add di, ax
    jmp .Lruntime_1ea3

.Lruntime_1e81:
    mov si, word ptr [bx]
    mov bx, word ptr [bx + 2]
    mov dx, 1
    test byte ptr [bx + 7], 0x40
    jne .Lruntime_1e9b
    {store} cmp bx, di
    jb .Lruntime_1ea1
    cmp bx, standard_streams_end
    jae .Lruntime_1e9b
    {store} xor dx, dx

.Lruntime_1e9b:
    {store} mov ax, bx
    inc cx
    call close_and_unlink_stream

.Lruntime_1ea1:
    {store} mov bx, si

.Lruntime_1ea3:
    test bx, bx
    jne .Lruntime_1e81
    {store} mov ax, cx
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret

initialize_stream_tty_mode:
    push bx
    {store} mov bx, ax
    test byte ptr [bx + 7], 0x20
    jne .Lruntime_1ed0
    mov ax, word ptr [bx + 8]
    call is_character_device
    test ax, ax
    je .Lruntime_1ed0
    or byte ptr [bx + 7], 0x20
    test byte ptr [bx + 7], 7
    jne .Lruntime_1ed0
    or byte ptr [bx + 7], 2

.Lruntime_1ed0:
    pop bx
    ret

write_file_handle:
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 2
    {store} mov si, ax
    mov word ptr [bp - 2], dx
    {store} mov di, bx
    call get_handle_mode
    test al, 0x80
    je .Lruntime_1f04
    mov al, 2
    {store} mov bx, si
    {store} xor dx, dx
    {store} xor cx, cx
    mov ah, 0x42
    int 0x21
    rcl dx, 1
    ror dx, 1
    {store} mov bx, ax
    test dx, dx
    jge .Lruntime_1f04

.Lruntime_1eff:
    call set_dos_error
    jmp .Lruntime_1f28

.Lruntime_1f04:
    mov dx, word ptr [bp - 2]
    {store} mov bx, si
    {store} mov cx, di
    mov ah, 0x40
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    {store} mov cx, ax
    test dx, dx
    jl .Lruntime_1eff
    {store} cmp ax, di
    je .Lruntime_1f26
    call get_errno_address
    {store} mov si, ax
    mov word ptr [si], 0xc

.Lruntime_1f26:
    {store} mov ax, cx

.Lruntime_1f28:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop cx
    ret

heapenable:
    push dx
    {store} mov dx, ax
    mov ax, word ptr [heap_enabled]
    mov word ptr [heap_enabled], dx
    pop dx
    ret

sbrk:
    add ax, word ptr [current_break]

set_program_break:
    push bx
    push cx
    push dx
    push es
    {store} mov dx, ax
    cmp ax, word ptr [stack_top]
    jae .Lruntime_1f59

.Lruntime_1f4b:
    call get_errno_address
    {store} mov bx, ax
    mov ax, 0xffff
    mov word ptr [bx], 5
    jmp .Lruntime_1f90

.Lruntime_1f59:
    {store} mov bx, ax
    mov cl, 4
    add bx, 0xf
    shr bx, cl
    test bx, bx
    jne .Lruntime_1f69
    mov bx, 0x1000

.Lruntime_1f69:
    mov ax, ds
    cmp byte ptr [dos_mode], 0
    jne .Lruntime_1f7d
    mov ax, ss
    sub ax, word ptr [psp_segment]
    {store} add bx, ax
    mov ax, word ptr [psp_segment]

.Lruntime_1f7d:
    mov es, ax
    mov ah, 0x4a
    int 0x21
    {load} sbb ax, ax
    test ax, ax
    jne .Lruntime_1f4b
    mov ax, word ptr [current_break]
    mov word ptr [current_break], dx

.Lruntime_1f90:
    pop es
    pop dx
    pop cx
    pop bx
    ret

is_character_device:
    push bx
    push cx
    push dx
    {store} mov bx, ax
    mov ax, 0x4400
    int 0x21
    {store} sbb cx, cx
    test dl, 0x80
    je .Lruntime_1fab
    mov ax, 1
    jmp .Lruntime_1fad

.Lruntime_1fab:
    {store} xor ax, ax

.Lruntime_1fad:
    pop dx
    pop cx
    pop bx
    ret

get_handle_mode:
    push bx
    push dx
    push si
    {store} mov dx, ax
    cmp ax, word ptr [handle_limit]
    jb .Lruntime_1fc0
    {store} xor ax, ax
    jmp .Lruntime_1ff9

.Lruntime_1fc0:
    {noimm8s} cmp ax, 5
    jg .Lruntime_1fef
    {store} mov bx, ax
    mov si, word ptr [handle_mode_pointer]
    shl bx, 1
    {store} add si, bx
    test byte ptr [si + 1], 0x40
    jne .Lruntime_1fef
    mov si, word ptr [handle_mode_pointer]
    {store} add si, bx
    or byte ptr [si + 1], 0x40
    call is_character_device
    test ax, ax
    je .Lruntime_1fef
    mov ax, word ptr [handle_mode_pointer]
    {store} add bx, ax
    or byte ptr [bx + 1], 0x20

.Lruntime_1fef:
    mov bx, word ptr [handle_mode_pointer]
    shl dx, 1
    {store} add bx, dx
    mov ax, word ptr [bx]

.Lruntime_1ff9:
    pop si
    pop dx
    pop bx
    ret

set_handle_mode:
    push bx
    mov bx, word ptr [handle_mode_pointer]
    shl ax, 1
    {store} add bx, ax
    or dh, 0x40
    mov word ptr [bx], dx
    pop bx
    ret

dispatch_interrupt_from_data_segment:
    push bx
    push cx
    push si
    push di
    push es
    {store} mov cx, dx
    mov dx, ds
    {store} mov bx, ax
    {store} mov ax, cx
    call dispatch_interrupt_vector
    pop es
    pop di
    pop si
    pop cx
    pop bx
    ret

segread:
    push bx
    {store} mov bx, ax
    mov ax, cs
    mov word ptr [bx + 2], ax
    mov ax, ds
    mov word ptr [bx + 6], ax
    mov ax, es
    mov word ptr [bx], ax
    mov ax, ss
    mov word ptr [bx + 4], ax
    pop bx
    ret

allocate_stream:
    push bx
    push dx
    push si
    mov si, word ptr [closed_stream_list]
    test si, si
    je .Lruntime_205b
    mov dx, word ptr [si]
    mov word ptr [closed_stream_list], dx
    mov bx, word ptr [si + 2]
    mov dx, word ptr [bx + 6]
    and dx, 0x4003
    or dl, 3
    jmp .Lruntime_2094

.Lruntime_205b:
    mov bx, static_stdio_streams
    jmp .Lruntime_207a

.Lruntime_2060:
    test byte ptr [bx + 6], 3
    jne .Lruntime_2077
    mov ax, 4
    call allocate_near_heap
    {store} mov si, ax
    test ax, ax
    je .Lruntime_20aa
    mov dx, 3
    jmp .Lruntime_2094

.Lruntime_2077:
    add bx, 0xe

.Lruntime_207a:
    cmp bx, static_stdio_streams_end
    jb .Lruntime_2060
    mov ax, 0x12
    mov dx, 0x4003
    call allocate_near_heap
    {store} mov bx, ax
    {store} mov si, ax
    test ax, ax
    je .Lruntime_20aa
    add bx, 4

.Lruntime_2094:
    mov word ptr [bx + 6], dx
    mov word ptr [bx], 0
    mov word ptr [si + 2], bx
    mov dx, word ptr [active_stream_list]
    mov word ptr [si], dx
    mov word ptr [active_stream_list], si
    jmp .Lruntime_20b5

.Lruntime_20aa:
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], 5
    {store} xor bx, ax

.Lruntime_20b5:
    {store} mov ax, bx
    pop si
    pop dx
    pop bx
    ret

unlink_stream:
    push bx
    push si
    push di
    {store} mov di, ax
    mov si, active_stream_list

.Lruntime_20c3:
    mov bx, word ptr [si]
    test bx, bx
    je .Lruntime_20e4
    cmp di, word ptr [bx + 2]
    je .Lruntime_20d2
    {store} mov si, bx
    jmp .Lruntime_20c3

.Lruntime_20d2:
    or byte ptr [di + 6], 3
    mov di, word ptr [bx]
    mov word ptr [si], di
    mov si, word ptr [closed_stream_list]
    mov word ptr [bx], si
    mov word ptr [closed_stream_list], bx

.Lruntime_20e4:
    pop di
    pop si

.Lruntime_20e6:
    pop bx
    ret

free_closed_streams:
    push bx

.Lruntime_20e9:
    cmp word ptr [closed_stream_list], 0
    je .Lruntime_20e6
    mov bx, word ptr [closed_stream_list]
    mov ax, word ptr [closed_stream_list]
    mov bx, word ptr [bx]
    call free_near_heap
    mov word ptr [closed_stream_list], bx
    jmp .Lruntime_20e9

fclose:
    push bx
    push dx
    mov bx, word ptr [active_stream_list]

.Lruntime_2108:
    test bx, bx
    jne .Lruntime_2111
    mov ax, 0xffff
    jmp .Lruntime_2120

.Lruntime_2111:
    cmp ax, word ptr [bx + 2]
    je .Lruntime_211a
    mov bx, word ptr [bx]
    jmp .Lruntime_2108

.Lruntime_211a:
    mov dx, 1
    call close_and_unlink_stream

.Lruntime_2120:
    pop dx
    pop bx
    ret

close_and_unlink_stream:
    push bx
    {store} mov bx, ax
    call shutdown_stream
    {store} mov dx, ax
    {store} mov ax, bx
    call unlink_stream
    {store} mov ax, dx
    pop bx
    ret

lowercase_hex_digit:
    {noimm8s} add ax, 0x30
    {noimm8s} cmp ax, 0x39
    jle .Lruntime_213f
    {noimm8s} add ax, 0x27

.Lruntime_213f:
    ret

format_temporary_filename:
    push bx
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 2
    {store} mov si, ax
    mov word ptr [bp - 2], dx
    call get_psp_segment
    mov bx, 4
    {store} mov dx, ax
    {store} mov di, si
    mov byte ptr [si], 0x74
    {store} add bx, si
    jmp .Lruntime_2170

.Lruntime_2160:
    {store} mov ax, dx
    and al, 0xf
    {store} xor ah, dh
    mov cl, 4
    call lowercase_hex_digit
    shr dx, cl
    mov byte ptr [bx], al
    dec bx

.Lruntime_2170:
    {store} cmp bx, di
    jne .Lruntime_2160
    mov cl, 4
    mov ax, word ptr [bp - 2]
    sar ax, cl
    and al, 0xf
    {store} xor ah, ah
    mov byte ptr [si + 5], 0x5f
    call lowercase_hex_digit
    mov byte ptr [si + 6], al
    mov ax, word ptr [bp - 2]
    and al, 0xf
    {store} xor ah, ah
    call lowercase_hex_digit
    mov byte ptr [si + 7], al
    mov byte ptr [si + 8], 0x2e
    mov byte ptr [si + 9], 0x74
    mov byte ptr [si + 0xa], 0x6d
    mov byte ptr [si + 0xb], 0x70
    mov byte ptr [si + 0xc], 0

.Lruntime_21aa:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop cx
    pop bx
    ret

shutdown_stream:
    push bx
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, 0x10
    {store} mov si, ax
    mov word ptr [bp - 2], dx
    cmp word ptr [si + 6], 0
    jne .Lruntime_21cc
    mov ax, 0xffff
    jmp .Lruntime_21aa

.Lruntime_21cc:
    {store} xor di, di
    test byte ptr [si + 7], 0x10
    je .Lruntime_21d9
    call flush_stream_buffer
    {store} mov di, ax

.Lruntime_21d9:
    {store} mov ax, si
    call stream_position
    {store} mov bx, ax
    cmp dx, -1
    jne .Lruntime_21ea
    {noimm8s} cmp ax, 0xffff
    je .Lruntime_21f4

.Lruntime_21ea:
    {store} mov cx, dx
    mov ax, word ptr [si + 8]
    {store} xor dx, dx
    call seek_file_handle

.Lruntime_21f4:
    cmp word ptr [bp - 2], 0
    je .Lruntime_2202
    mov ax, word ptr [si + 8]
    call close_file_handle
    {store} or di, ax

.Lruntime_2202:
    test byte ptr [si + 6], 8
    je .Lruntime_2213
    mov ax, word ptr [si + 4]
    call free_near_heap
    mov word ptr [si + 4], 0

.Lruntime_2213:
    test byte ptr [si + 7], 8
    je .Lruntime_222a
    lea ax, [bp - 0x10]
    mov dl, byte ptr [si + 0xd]
    {store} xor dh, dh
    call format_temporary_filename
    lea ax, [bp - 0x10]
    call return_invalid_stream_position

.Lruntime_222a:
    {store} mov ax, di
    jmp .Lruntime_21aa

interrupt_dispatch_alignment:
    .zero 1

dispatch_interrupt_vector:
    push bp
    push ds
    push dx
    push ax
    {load} xor bh, bh
    {load} mov cx, bx
    shl bx, 1
    {load} add bx, cx
    add bx, OFFSET FLAT:interrupt_vector_thunks_offset
    mov cx, cs
    mov es, cx
    call load_interrupt_registers
    push bx
    push ds
    push bp
    {load} mov bp, sp
    lds bx, dword ptr [bp + 6]
    pushf
    pop word ptr [bx + 0x12]
    mov word ptr [bx], ax
    mov word ptr [bx + 4], cx
    mov word ptr [bx + 6], dx
    mov word ptr [bx + 0xa], si
    mov word ptr [bx + 0xc], di
    pop word ptr [bx + 8]
    pop word ptr [bx + 0xe]
    pop word ptr [bx + 2]
    mov word ptr [bx + 0x10], es
    add sp, 4
    pop ds
    pop bp
    ret

load_interrupt_registers:
    push es
    push bx
    mov ds, dx
    {load} mov bx, ax
    push word ptr [bx + 0xe]
    mov ax, word ptr [bx]
    mov cx, word ptr [bx + 4]
    mov dx, word ptr [bx + 6]
    mov si, word ptr [bx + 0xa]
    mov di, word ptr [bx + 0xc]
    mov bp, word ptr [bx + 8]
    mov es, word ptr [bx + 0x10]
    mov bx, word ptr [bx + 2]
    pop ds
    retf

interrupt_vector_thunks:
    .set .Linterrupt_vector, 0
    .rept 256
        interrupt_vector_thunk .Linterrupt_vector
        .set .Linterrupt_vector, .Linterrupt_vector + 1
    .endr

interrupt_absolute_disk_read:
    int 0x25
    jae .Lruntime_259c
    popf
    stc
    ret

.Lruntime_259c:
    popf
    clc
    ret

interrupt_absolute_disk_write:
    int 0x26
    jae .Lruntime_25a6
    popf
    stc
    ret

.Lruntime_25a6:
    popf
    clc
    ret

get_psp_segment:
    mov ax, word ptr [psp_segment]
    ret

stream_position:
    push bx
    push cx
    push si
    {store} mov bx, ax
    mov ax, word ptr [bx + 8]
    call current_file_position
    {store} mov cx, ax
    {store} mov si, dx
    cmp dx, -1
    jne .Lruntime_25cd
    {noimm8s} cmp ax, 0xffff
    jne .Lruntime_25cd
    mov ax, 0xffff
    {store} mov dx, ax
    jmp .Lruntime_25ef

.Lruntime_25cd:
    cmp word ptr [bx + 2], 0
    je .Lruntime_25ef
    test byte ptr [bx + 7], 0x10
    je .Lruntime_25e3
    mov ax, word ptr [bx + 2]
    cwd
    {store} add ax, cx
    {store} adc dx, si
    jmp .Lruntime_25ef

.Lruntime_25e3:
    mov ax, word ptr [bx + 2]
    cwd
    {store} sub cx, ax
    {store} sbb si, dx
    {store} mov ax, cx
    {store} mov dx, si

.Lruntime_25ef:
    pop si
    pop cx
    pop bx
    ret

return_invalid_stream_position:
    {disp16} jmp .Lruntime_2605

current_file_position:
    push bx
    push cx
    mov dx, 1
    {store} xor bx, bx
    {store} xor cx, cx
    call seek_file_handle
    pop cx
    pop bx
    ret

.Lruntime_2605:
    push bx
    push dx
    {store} mov dx, ax
    mov ah, 0x41
    int 0x21
    {store} sbb dx, dx
    {store} mov bx, ax
    test dx, dx
    jge .Lruntime_261a
    call set_dos_error
    jmp .Lruntime_261c

.Lruntime_261a:
    {store} xor ax, ax

.Lruntime_261c:
    pop dx
    pop bx
    ret

dgroup_paragraph_alignment:
    .zero 1

dos_runtime_end:
