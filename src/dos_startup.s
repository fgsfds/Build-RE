# DOS/4GW small-model startup and local Watcom runtime at load [0x030e,0x09bb).
# PowerSlave-RE restoration (2026-11-24), from the pinned stub.
# See docs/DOS-STUB-SOURCE.md for byte proof and Watcom source-family comparisons.
.intel_syntax noprefix
.intel_mnemonic
.code16
.text

# Standalone offsets and paragraph values. A full stub supplies these symbols.
.ifndef complete_mz_stub
    .globl ps_module_start, ps_module_end
    .set ps_module_start, dos_c_start
    .set ps_module_end, dos_startup_end
    .equ dos_load_origin, 0x030e
    .equ dos_dgroup_segment_value, 0x0262
    .equ dos_code_segment_value, 0
    .equ begtext_anchor, 0x0003
    .equ watcom_null_area, 0x0000
    .equ exec_path_variable, 0x0192
    .equ current_break, 0x01f4
    .equ psp_segment, 0x01f6
    .equ dos_version_major, 0x01f8
    .equ dos_version_minor, 0x01f9
    .equ dos_mode, 0x01fa
    .equ stack_low, 0x01fc
    .equ stack_top, 0x01fe
    .equ no87_environment, 0x0204
    .equ get_overlay_stack, 0x0206
    .equ get_overlay_stack_segment, 0x0208
    .equ restore_overlay_stack, 0x020a
    .equ restore_overlay_stack_segment, 0x020c
    .equ close_overlay_file, 0x020e
    .equ close_overlay_file_segment, 0x0210
    .equ fpe_handler, 0x0212
    .equ fpe_handler_segment, 0x0214
    .equ command_line_pointer, 0x0216
    .equ command_line_segment, 0x0218
    .equ program_name_pointer, 0x021a
    .equ program_name_segment, 0x021c
    .equ heap_growth_minimum, 0x036a
    .equ initializer_table, 0x03aa
    .equ finalizer_table, 0x03c8
    .equ dgroup_bss_start, 0x03ce
    .equ program_argv, 0x0426
    .equ program_argc, 0x0428
    .equ dgroup_bss_end, 0x042c

    .set launcher_main, dos_c_start + (0x0066 - dos_load_origin)
    .set get_environment_value, dos_c_start + (0x00b5 - dos_load_origin)
    .set get_errno_address, dos_c_start + (0x02d1 - dos_load_origin)
    .set get_doserrno_address, dos_c_start + (0x02d5 - dos_load_origin)
    .set exit_with_hooks, dos_c_start + (0x02f3 - dos_load_origin)
    .set translate_dos_status, dos_c_start + (0x0be6 - dos_load_origin)
    .set allocate_near_heap, dos_c_start + (0x0c61 - dos_load_origin)
    .set copy_bounded_cstr, dos_c_start + (0x0cb4 - dos_load_origin)
    .set execve_loader, dos_c_start + (0x0cdd - dos_load_origin)
    .set copy_memory, dos_c_start + (0x10ce - dos_load_origin)
    .set prepare_stream_buffer, dos_c_start + (0x10ed - dos_load_origin)
    .set flush_stream_buffer, dos_c_start + (0x114a - dos_load_origin)
.endif

.equ psp_memory_limit, 2
.equ psp_environment_word, 0x2c
.equ psp_command_tail_text, 0x81
.equ paragraph_alignment_mask, 0xf0
.equ paragraph_alignment_slop, 15
.equ max_near_break, 0xfffe
.equ emergency_stack_room, 0x80
.equ null_sentinel_words, 16
.equ null_sentinel_value, 0x0101
.equ no87_lowercase_prefix, 0x6f6e
.equ no87_numeric_suffix, 0x3738
.equ lowercase_two_ascii, 0x2020
.equ dos_interrupt, 0x21
.equ dos_set_memory_block, 0x4a
.equ dos_get_version, 0x30
.equ dos_open_for_write, 0x3d01
.equ dos_write, 0x40
.equ dos_exit, 0x4c
.equ dos_query_attributes, 0x4300
.equ dos_get_directory, 0x47
.equ dos_get_disk, 0x19
.equ file_write_access, 2
.equ dos_read_only_attribute, 1
.equ dos_write_denied, 0x0600
.equ ascii_upper_a, 0x41
.equ ascii_upper_z, 0x5a
.equ ascii_lowercase_bit, 0x20
.equ exec_frame_size, 0x98
.equ exec_frame_bias, 0x80
.equ exec_path_buffer_size, 0x90
.equ exec_path_buffer, -0x18
.equ exec_argv_slot, 0x78
.equ exec_filename_length, 0x7a
.equ exec_path_component_length, 0x7c
.equ exec_path_component_bound, 0x7e
.equ cwd_frame_size, 0x90
.equ cwd_path_buffer, -0x90
.equ cwd_directory_buffer, cwd_path_buffer + 3
.equ errno_no_entry, 1
.equ errno_argument_list, 2
.equ errno_bad_file, 4
.equ errno_no_memory, 5
.equ dos_errno_bad_environment, 10
.equ end_of_file, -1
.equ file_buffer_cursor, 0
.equ file_buffer_count, 2
.equ file_buffer_base, 4
.equ file_flags, 6
.equ file_status, 7
.equ file_buffer_capacity, 10
.equ default_heap_growth, 0x2000
.equ priority_record_size, 6
.equ priority_value, 1
.equ priority_proc_offset, 2
.equ priority_proc_segment, 4
.equ priority_far_kind, 1
.equ priority_called_kind, 2
.equ newline_cr, 13
.equ newline_lf, 10

# The main stream executes TEST. Branches into its immediate use the shared
# bytes as DEC SI, MOV DI,CX, or STOSB, with no extra bytes in the span.
.equ skip_two_si_decrements, 0x4e4e
.equ skip_clear_di_move, 0xcf89
.equ skip_nul_store, 0xaa
.set .Lback_up_two_characters, .Lskip_character_retreat + 1
.set .Lback_up_one_character, .Lskip_character_retreat + 2
.set .Lzero_di_for_missing_byte, .Lskip_zero_to_di + 1
.set .Lappend_trailing_nul, .Lskip_trailing_store + 1
# Near pointers stored in runtime registers are load offsets within CS.
.set not_enough_memory_offset, dos_load_origin + (not_enough_memory_message - dos_c_start)
.set null_assignment_offset, dos_load_origin + (null_assignment_message - dos_c_start)
.set console_device_offset, dos_load_origin + (console_device_name - dos_c_start)
.set empty_far_overlay_offset, dos_load_origin + (empty_far_overlay_hook - dos_c_start)
.set empty_far_fpe_offset, dos_load_origin + (empty_far_fpe_handler - dos_c_start)
.set compare_init_offset, dos_load_origin + (compare_init_priority - dos_c_start)
.set compare_fini_offset, dos_load_origin + (compare_fini_priority - dos_c_start)

# MZ entry jumps past initialized code-segment data.
dos_c_start:
    jmp .Lsetup_dgroup_stack

# This string pair shares one terminator. The exit diagnostic starts midway.
watcom_copyright:
    .ascii "WATCOM C Run-Time system code is provided on an \"as is\" basis and is "
    .ascii "(c) Copyright by WATCOM International Corp. 1988-1993. All rights reserved."
null_assignment_message:
    .asciz "\r\n*** NULL assignment detected\r\n"
not_enough_memory_message:
    .asciz "Not enough memory\r\n"
console_device_name:
    .asciz "con"
begtext_pointer:
    .word begtext_anchor

# Enter with DS at the PSP and SP supplied by the MZ header.
.Lsetup_dgroup_stack:
    sti
.Lload_startup_dgroup:
.set mz_reloc_load_startup_dgroup, .Lload_startup_dgroup + 1
    mov cx, dos_dgroup_segment_value
    mov es, cx
    mov bx, dgroup_bss_end
    add bx, paragraph_alignment_slop
    and bl, paragraph_alignment_mask
    mov word ptr es:[stack_low], bx
    mov word ptr es:[psp_segment], ds
    {load} add bx, sp
    add bx, paragraph_alignment_slop
    and bl, paragraph_alignment_mask
    mov ss, cx
    {load} mov sp, bx
    mov word ptr es:[stack_top], bx
    {load} mov dx, bx
    shr dx, 1
    shr dx, 1
    shr dx, 1
    shr dx, 1
    cmp byte ptr es:[dos_mode], 0
    jne .Ltrim_psp_tail
    mov cx, word ptr [psp_memory_limit]
    mov ax, es
    {load} sub cx, ax
    {load} cmp dx, cx
    jb .Lresize_memory_block
    mov bx, 1
    mov ax, OFFSET FLAT:not_enough_memory_offset
    mov dx, cs
    jmp terminate_with_message

.Lresize_memory_block:
    mov ax, es
    {load} mov bx, dx
    shl bx, 1
    shl bx, 1
    shl bx, 1
    shl bx, 1
    jne .Lsave_program_break
    mov bx, max_near_break

.Lsave_program_break:
    mov word ptr es:[current_break], bx
    {load} mov bx, dx
    {load} add bx, ax
    mov ax, word ptr es:[psp_segment]
    mov es, ax
    {load} sub bx, ax
    mov ah, dos_set_memory_block
    int dos_interrupt

# Strip leading spaces, then stash a far pointer to the copied tail.
.Ltrim_psp_tail:
    mov di, ds
    mov es, di
    mov di, psp_command_tail_text
    mov cl, byte ptr [di - 1]
    mov ch, 0
    cld
    mov al, 0x20
    repe scasb
    lea si, [di - 1]
.Lload_command_dgroup:
.set mz_reloc_load_command_dgroup, .Lload_command_dgroup + 1
    mov dx, dos_dgroup_segment_value
    mov es, dx
    mov di, word ptr es:[stack_low]
    mov word ptr es:[command_line_pointer], di
    mov word ptr es:[command_line_segment], es
    je .Lterminate_command_tail
    inc cx
    rep movsb

.Lterminate_command_tail:
    {load} sub al, al
    stosb
    mov al, 0
    stosb
    dec di
    mov ah, dos_get_version
    int dos_interrupt
    mov byte ptr es:[dos_version_major], al
    mov byte ptr es:[dos_version_minor], ah
    {load} mov cx, di
    cmp al, 3
    jb .Lsave_executable_path
    mov ds, word ptr [psp_environment_word]
    {load} sub si, si
    {load} xor bp, bp

# Recognize a NO87 prefix while finding the end of the environment.
.Linspect_environment_entry:
    mov ax, word ptr [si]
    or ax, lowercase_two_ascii
    cmp ax, no87_lowercase_prefix
    jne .Lskip_environment_entry
    mov ax, word ptr [si + 2]
    cmp ax, no87_numeric_suffix
    jne .Lskip_environment_entry
    inc bp

.Lskip_environment_entry:
    cmp byte ptr [si], 0
    lodsb
    jne .Lskip_environment_entry
    cmp byte ptr [si], 0
    jne .Linspect_environment_entry
    lodsb
    inc si
    inc si

# Copy the executable name after the DOS 3+ environment word.
.Lcopy_executable_path:
    cmp byte ptr [si], 0
    movsb
    jne .Lcopy_executable_path

.Lsave_executable_path:
    {load} mov si, cx
    mov word ptr es:[program_name_pointer], si
    mov word ptr es:[program_name_segment], es
    mov ax, word ptr es:[psp_segment]
    mov es, ax
    {load} mov bx, sp
.Lload_program_dgroup:
.set mz_reloc_load_program_dgroup, .Lload_program_dgroup + 1
    mov dx, dos_dgroup_segment_value
    mov ds, dx
    mov es, dx
    mov word ptr [no87_environment], bp
    mov word ptr [stack_low], di
    mov cx, dgroup_bss_end
    mov di, dgroup_bss_start
    {load} sub cx, di
    mov al, 0
    rep stosb
    cmp word ptr [get_overlay_stack], 0
    jne .Lset_default_fpe_handler
    mov ax, OFFSET FLAT:empty_far_overlay_offset
    mov word ptr [get_overlay_stack], ax
    mov word ptr [get_overlay_stack_segment], cs
    mov word ptr [restore_overlay_stack], ax
    mov word ptr [restore_overlay_stack_segment], cs
    mov word ptr [close_overlay_file], ax
    mov word ptr [close_overlay_file_segment], cs

# Install far default callbacks and run the small-model initializer path.
.Lset_default_fpe_handler:
    {load} xor bp, bp
    mov ax, OFFSET FLAT:empty_far_fpe_offset
    mov word ptr [fpe_handler], ax
    mov word ptr [fpe_handler_segment], cs
    call call_initializers
    call watcom_c_main

# Check the low-memory sentinel while preserving the DOS return status.
terminate_process:
    push ax
.Lload_exit_dgroup:
.set mz_reloc_load_exit_dgroup, .Lload_exit_dgroup + 1
    mov dx, dos_dgroup_segment_value
    mov ds, dx
    cld
    lea di, [watcom_null_area]
    mov es, dx
    mov cx, null_sentinel_words
    mov ax, null_sentinel_value
    repe scasw
    pop ax
    je .Lfinalize_and_exit
    {load} mov bx, ax
    mov ax, OFFSET FLAT:null_assignment_offset
    mov dx, cs

# Print a far ASCIIZ diagnostic and exit with the supplied status.
terminate_with_message:
    mov sp, dgroup_bss_end + emergency_stack_room
    push bx
    push ax
    push dx
.Lload_console_code:
.set mz_reloc_load_console_code, .Lload_console_code + 1
    mov dx, dos_code_segment_value
    mov ds, dx
    mov dx, OFFSET FLAT:console_device_offset
    mov ax, dos_open_for_write
    int dos_interrupt
    {load} mov bx, ax
    pop ds
    pop dx
    {load} mov si, dx
    cld

.Lmeasure_exit_message:
    lodsb
    cmp al, 0
    jne .Lmeasure_exit_message
    {load} mov cx, si
    {load} sub cx, dx
    dec cx
    mov ah, dos_write
    int dos_interrupt
    pop ax

.Lfinalize_and_exit:
    push ax
    call call_finalizers
    pop ax
    mov ah, dos_exit
    int dos_interrupt

# Reload DS without disturbing AX. DOS adds its load segment to the word.
load_data_segment:
    push ax
.Lload_runtime_dgroup:
.set mz_reloc_load_runtime_dgroup, .Lload_runtime_dgroup + 1
    mov ax, dos_dgroup_segment_value
    mov ds, ax
    pop ax
    ret

# Independent far returns serve the exception and overlay callback slots.
empty_far_fpe_handler:
    retf

empty_far_overlay_hook:
    retf

# Return the ASCIIZ length at DS:AX.
cstr_length:
    push cx
    push di
    push es
    {store} mov di, ax
    mov ax, ds
    mov es, ax
    mov cx, 0xffff
    {store} xor ax, ax
    repne scasb
    not cx
    dec cx
    {store} mov ax, cx
    pop es
    pop di
    pop cx
    ret

# Compare at most BX bytes at DS:AX and DS:DX ignoring ASCII case.
cstr_ncasecmp:
    push si
    push di
    {store} mov di, ax
    {store} mov si, dx

.Lcheck_comparison_count:
    test bx, bx
    jne .Lfold_left_character
    {store} xor ax, ax
    jmp .Lncasecmp_return

.Lfold_left_character:
    mov al, byte ptr [di]
    mov ah, byte ptr [si]
    cmp al, ascii_upper_a
    jb .Lfold_right_character
    cmp al, ascii_upper_z
    ja .Lfold_right_character
    add al, ascii_lowercase_bit

.Lfold_right_character:
    cmp ah, ascii_upper_a
    jb .Lcompare_folded_characters
    cmp ah, ascii_upper_z
    ja .Lcompare_folded_characters
    add ah, ascii_lowercase_bit

.Lcompare_folded_characters:
    {store} cmp al, ah
    je .Lcheck_equal_for_nul
    {store} mov bl, al
    {store} xor bh, bh
    {store} mov al, ah
    {store} xor ah, ah
    {store} sub bx, ax
    {store} mov ax, bx
    jmp .Lncasecmp_return

.Lcheck_equal_for_nul:
    test ah, ah
    jne .Ladvance_comparison
    {store} xor al, al
    jmp .Lncasecmp_return

.Ladvance_comparison:
    dec bx
    inc si
    inc di
    jmp .Lcheck_comparison_count

.Lncasecmp_return:
    pop di
    pop si
    ret

# Find character DL in the ASCIIZ string at DS:AX.
cstr_find_char:
    push si
    {store} mov si, ax

.Lscan_two_character_words:
    lodsw
    {store} cmp al, dl
    je .Lback_up_two_characters
    test al, al
    je .Lcharacter_absent
    {store} cmp ah, dl
    je .Lback_up_one_character
    test ah, ah
    je .Lcharacter_absent
    lodsw
    {store} cmp al, dl
    je .Lback_up_two_characters
    test al, al
    je .Lcharacter_absent
    {store} cmp ah, dl
    je .Lback_up_one_character
    test ah, ah
    jne .Lscan_two_character_words

.Lcharacter_absent:
    {store} xor si, si

.Lskip_character_retreat:
    test ax, skip_two_si_decrements
    {store} mov ax, si
    pop si
    ret

# Find DL in at most BX bytes at DS:AX.
find_byte_in_buffer:
    push cx
    push di
    push es
    {store} mov cx, bx
    {store} mov di, ax
    {store} mov al, dl
    jcxz .Lzero_di_for_missing_byte
    mov dx, ds
    mov es, dx
    repne scasb
    jne .Lzero_di_for_missing_byte
    dec di

.Lskip_zero_to_di:
    test ax, skip_clear_di_move
    {store} mov ax, di
    pop es
    pop di
    pop cx
    ret

# Apply the requested access mode to DOS file attributes.
check_file_access:
    push bx
    push cx
    {store} mov bx, dx
    {store} mov dx, ax
    mov ax, dos_query_attributes
    int dos_interrupt
    jb .Ltranslate_access_status
    test bl, file_write_access
    je .Ltranslate_access_status
    test cl, dos_read_only_attribute
    je .Ltranslate_access_status
    mov ax, dos_write_denied
    stc

.Ltranslate_access_status:
    {store} sbb dx, dx
    call translate_dos_status
    pop cx
    pop bx
    ret

# Construct the current drive and directory, allocating when AX is null.
get_current_directory:
    push bx
    push cx
    push si
    push bp
    {store} mov bp, sp
    sub sp, cwd_frame_size
    {store} mov bx, ax
    {store} mov cx, dx
    lea si, [bp + cwd_directory_buffer]
    {store} xor dl, dl
    mov ah, dos_get_directory
    int dos_interrupt
    {store} sbb dx, dx
    test dx, dx
    jge .Lprepend_current_drive
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], errno_no_entry

.Lcwd_failure:
    {store} xor ax, ax
    jmp .Lcwd_return

.Lprepend_current_drive:
    mov ah, dos_get_disk
    int dos_interrupt
    add al, ascii_upper_a
    mov byte ptr [bp + cwd_path_buffer], al
    mov byte ptr [bp + cwd_path_buffer + 1], 0x3a
    lea ax, [bp + cwd_path_buffer]
    mov byte ptr [bp + cwd_path_buffer + 2], 0x5c
    call cstr_length
    {store} mov dx, ax
    inc dx
    test bx, bx
    jne .Lcopy_current_directory
    {store} mov ax, dx
    call allocate_near_heap
    {store} mov bx, ax
    test ax, ax
    jne .Luse_allocated_path_length
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], errno_no_memory
    jmp .Lcwd_failure

.Luse_allocated_path_length:
    {store} mov cx, dx

.Lcopy_current_directory:
    lea dx, [bp + cwd_path_buffer]
    {store} mov ax, bx
    {store} mov bx, cx
    call copy_bounded_cstr

.Lcwd_return:
    {store} mov sp, bp
    pop bp
    pop si
    pop cx
    pop bx
    ret

# Copy the ASCIIZ string from DS:DX to DS:AX.
cstr_copy:
    push si
    push di
    {store} mov di, ax
    {store} mov si, dx
    push di
    test si, 1
    je .Lcopy_aligned_words
    lodsb
    mov byte ptr [di], al
    inc di
    cmp al, 0
    je .Lstrcpy_return

.Lcopy_aligned_words:
    mov ax, word ptr [si]
    test al, al
    je .Lcopy_trailing_nul
    mov word ptr [di], ax
    add di, 2
    test ah, ah
    je .Lstrcpy_return
    mov ax, word ptr [si + 2]
    test al, al
    je .Lcopy_trailing_nul
    mov word ptr [di], ax
    add si, 4
    add di, 2
    test ah, ah
    jne .Lcopy_aligned_words
    je .Lstrcpy_return

.Lcopy_trailing_nul:
    mov byte ptr [di], al

.Lstrcpy_return:
    pop ax
    pop di
    pop si
    ret

# Append the ASCIIZ string from DS:DX to DS:AX.
cstr_concat:
    push cx
    push si
    push di
    push es
    {store} mov di, ax
    {store} mov si, dx
    push di
    mov ax, ds
    mov es, ax
    mov cx, 0xffff
    {store} xor ax, ax
    repne scasb
    dec di

.Lappend_word_pair:
    lodsw
    test al, al
    je .Lappend_trailing_nul
    stosw
    test ah, ah
    je .Lstrcat_return
    lodsw
    test al, al
    je .Lappend_trailing_nul
    stosw
    test ah, ah
    jne .Lappend_word_pair

.Lskip_trailing_store:
    test al, skip_nul_store

.Lstrcat_return:
    pop di
    {store} mov ax, di
    pop es
    pop di
    pop si
    pop cx
    ret

# Try execve first, then search PATH for an unqualified executable.
execvpe_loader:
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    sub sp, exec_frame_size
    sub bp, exec_frame_bias
    {store} mov si, ax
    mov word ptr [bp + exec_argv_slot], dx
    {store} mov cx, bx
    call execve_loader
    {store} mov di, ax
    {store} mov dx, ax
    {noimm8s} cmp ax, end_of_file
    jne .Lreturn_exec_status
    call get_errno_address
    {store} mov bx, ax
    cmp word ptr [bx], errno_no_entry
    jne .Lreturn_exec_status
    cmp byte ptr [si], 0x5c
    je .Lreturn_exec_status
    cmp byte ptr [si], 0
    je .Lreturn_exec_status
    cmp byte ptr [si + 1], 0x3a
    je .Lreturn_exec_status
    mov ax, exec_path_variable
    call get_environment_value
    {store} mov bx, ax
    test ax, ax
    jne .Lprepare_exec_path_search
    {store} mov ax, di
    jmp .Lexecvpe_return

.Lreturn_exec_status:
    jmp .Lrestore_exec_status

.Lprepare_exec_path_search:
    {store} mov ax, si
    call cstr_length
    inc ax
    mov word ptr [bp + exec_filename_length], ax
    mov ax, exec_path_buffer_size
    sub ax, word ptr [bp + exec_filename_length]
    mov word ptr [bp + exec_path_component_bound], ax

.Lscan_exec_path_component:
    cmp byte ptr [bx], 0
    je .Lreturn_exec_status
    {store} mov ax, bx
    mov dx, 0x3b
    call cstr_find_char
    {store} mov di, ax
    test ax, ax
    jne .Lmeasure_exec_path_component
    {store} mov ax, bx
    call cstr_length
    {store} mov di, bx
    {store} add di, ax

.Lmeasure_exec_path_component:
    {store} mov ax, di
    {store} sub ax, bx
    mov word ptr [bp + exec_path_component_length], ax
    cmp ax, word ptr [bp + exec_path_component_bound]
    jbe .Lcopy_exec_path_component
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], errno_argument_list
    call get_doserrno_address
    {store} mov bx, ax
    mov word ptr [bx], dos_errno_bad_environment
    mov ax, end_of_file
    jmp .Lexecvpe_return

.Lcopy_exec_path_component:
    lea ax, [bp + exec_path_buffer]
    {store} mov dx, bx
    mov bx, word ptr [bp + exec_path_component_length]
    call copy_memory
    lea bx, [bp + exec_path_buffer]
    add bx, word ptr [bp + exec_path_component_length]
    cmp byte ptr [bx - 1], 0x5c
    je .Lappend_executable_name
    mov byte ptr [bx], 0x5c
    inc bx

.Lappend_executable_name:
    {store} mov ax, bx
    {store} mov dx, si
    mov bx, word ptr [bp + exec_filename_length]
    call copy_memory
    lea ax, [bp + exec_path_buffer]
    mov dx, word ptr [bp + exec_argv_slot]
    {store} mov bx, cx
    call execve_loader
    {store} mov dx, ax
    {noimm8s} cmp ax, end_of_file
    jne .Lrestore_exec_status
    call get_errno_address
    {store} mov bx, ax
    cmp word ptr [bx], errno_no_entry
    jne .Lrestore_exec_status
    cmp byte ptr [di], 0x3b
    jne .Lrestore_exec_status
    lea bx, [di + 1]
    jmp .Lscan_exec_path_component

.Lrestore_exec_status:
    {store} mov ax, dx

.Lexecvpe_return:
    lea sp, [bp + exec_frame_bias]
    pop bp
    pop di
    pop si
    pop cx
    ret

# Write the ASCIIZ string to a FILE with the historical buffering flags.
write_cstr_to_stream:
    push bx
    push cx
    push si
    push di
    {store} mov si, ax
    {store} mov bx, dx
    cmp word ptr [bx + file_buffer_base], 0
    jne .Lcheck_string_output_mode
    {store} mov ax, dx
    call prepare_stream_buffer

.Lcheck_string_output_mode:
    {store} xor di, di
    test byte ptr [bx + file_status], 4
    je .Linitialize_string_output
    and byte ptr [bx + file_status], 0xfb
    mov di, 1
    or byte ptr [bx + file_status], 2

.Linitialize_string_output:
    {store} xor cx, cx

.Lwrite_string_character:
    mov al, byte ptr [si]
    {store} xor ah, ah
    inc si
    test ax, ax
    je .Lrestore_string_output_mode
    {store} mov dx, bx
    call write_char_to_stream
    {noimm8s} cmp ax, end_of_file
    jne .Lwrite_string_character
    {store} mov cx, ax

.Lrestore_string_output_mode:
    test di, di
    je .Lfputs_return
    and byte ptr [bx + file_status], 0xfd
    or byte ptr [bx + file_status], 4
    test cx, cx
    jne .Lfputs_return
    {store} mov ax, bx
    call flush_stream_buffer
    {store} mov cx, ax

.Lfputs_return:
    {store} mov ax, cx
    pop di
    pop si
    pop cx
    pop bx
    ret

# Write a character, translating LF to CR LF for text streams.
write_char_to_stream:
    push bx
    push cx
    push si
    push di
    {store} mov cx, ax
    {store} mov bx, dx
    test byte ptr [bx + file_flags], 2
    jne .Lprepare_file_buffer
    call get_errno_address
    {store} mov si, ax
    mov word ptr [si], errno_bad_file
    mov ax, end_of_file
    or byte ptr [bx + file_flags], 0x20
    {disp16} jmp .Lfputc_return

.Lprepare_file_buffer:
    cmp word ptr [bx + file_buffer_base], 0
    jne .Lchoose_newline_translation
    {store} mov ax, dx
    call prepare_stream_buffer

.Lchoose_newline_translation:
    mov si, 0x400
    cmp cx, newline_lf
    jne .Lbuffer_output_character
    mov si, 0x600
    test byte ptr [bx + file_flags], 0x40
    jne .Lbuffer_output_character
    or byte ptr [bx + file_status], 0x10
    mov di, word ptr [bx + file_buffer_cursor]
    mov byte ptr [di], newline_cr
    inc word ptr [bx + file_buffer_cursor]
    inc word ptr [bx + file_buffer_count]
    mov ax, word ptr [bx + file_buffer_count]
    cmp ax, word ptr [bx + file_buffer_capacity]
    jne .Lbuffer_output_character
    {store} mov ax, bx
    call flush_stream_buffer
    test ax, ax
    je .Lbuffer_output_character

.Lfputc_error:
    mov ax, end_of_file
    jmp .Lfputc_return

.Lbuffer_output_character:
    or byte ptr [bx + file_status], 0x10
    mov di, word ptr [bx + file_buffer_cursor]
    mov byte ptr [di], cl
    inc word ptr [bx + file_buffer_cursor]
    inc word ptr [bx + file_buffer_count]
    test word ptr [bx + file_flags], si
    jne .Lflush_output_buffer
    mov ax, word ptr [bx + file_buffer_count]
    cmp ax, word ptr [bx + file_buffer_capacity]
    jne .Lfputc_success

.Lflush_output_buffer:
    {store} mov ax, bx
    call flush_stream_buffer
    test ax, ax
    jne .Lfputc_error

.Lfputc_success:
    {store} mov al, cl
    {store} xor ah, ah

.Lfputc_return:
    pop di
    pop si
    pop cx
    pop bx
    ret

# Load argv and argc from DGROUP and call the launcher main.
watcom_c_main:
    push dx
    mov dx, word ptr [program_argv]
    mov ax, word ptr [program_argc]
    mov word ptr [heap_growth_minimum], default_heap_growth
    call launcher_main
    jmp exit_with_hooks

# Select a record with the priority comparator, call it and mark it used.
run_priority_table:
    push ds
    push bx
    call load_data_segment

.Lselect_priority_record:
    {load} mov bx, di
    push si
    {load} mov al, dl

.Lscan_priority_table:
    {load} cmp si, di
    jae .Lcheck_selected_record
    cmp byte ptr [si], priority_called_kind
    je .Lnext_priority_record
    call cx
    ja .Lnext_priority_record
    {load} mov bx, si
    mov al, byte ptr [si + priority_value]

.Lnext_priority_record:
    add si, priority_record_size
    jmp .Lscan_priority_table

.Lcheck_selected_record:
    pop si
    {load} cmp bx, di
    je .Lpriority_table_return
    mov ax, word ptr [bx + priority_proc_offset]
    push ds
    cmp byte ptr [bx], priority_far_kind
    jne .Lcall_near_record
    or ax, word ptr [bx + priority_proc_segment]
    je .Lmark_far_record_called
    # AT&T syntax selects the 16:16 indirect call through the record.
    .att_syntax prefix
    lcall *priority_proc_offset(%bx)
    .intel_syntax noprefix

.Lmark_far_record_called:
    jmp .Lmark_record_called

.Lcall_near_record:
    {load} or ax, ax
    je .Lmark_record_called
    call word ptr [bx + priority_proc_offset]

.Lmark_record_called:
    pop ds
    mov byte ptr [bx], priority_called_kind
    jmp .Lselect_priority_record

.Lpriority_table_return:
    pop bx
    pop ds
    ret

compare_init_priority:
    cmp byte ptr [si + priority_value], al
    ret

# Traverse the initializer range in ascending priority order.
call_initializers:
    push di
    push si
    push dx
    push cx
    mov si, initializer_table
    mov di, finalizer_table
    mov cx, OFFSET FLAT:compare_init_offset
    mov dl, 0xff
    call run_priority_table
    pop cx
    pop dx
    pop si
    pop di
    ret

compare_fini_priority:
    cmp al, byte ptr [si + priority_value]
    ret

# Traverse the finalizer range in descending priority order.
call_finalizers:
    push di
    push si
    push dx
    push cx
    mov si, finalizer_table
    mov di, dgroup_bss_start
    mov cx, OFFSET FLAT:compare_fini_offset
    mov dl, 0
    call run_priority_table
    pop cx
    pop dx
    pop si
    pop di
    ret

# Far-call adapters share the bodies used by the near callers.
far_init_thunk:
    call call_initializers
    retf

far_fini_thunk:
    call call_finalizers
    retf

dos_startup_end:
