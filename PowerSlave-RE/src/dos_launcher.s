# This source was reconstructed from the pinned DOS stub. The Open Watcom
# wstub.c is a source-family reference under the Sybase Open Watcom Public
# License 1.0. See proof.md for attribution and differences.

# 16-bit DOS/4GW launcher and local runtime entries at load [0x0008,0x030e).
# Encoding selectors express the observed register forms and operand widths.
.intel_syntax noprefix
.intel_mnemonic
.code16
.text
.globl ps_module_start, ps_module_end

# Isolated-span bindings. A complete stub can provide all of these symbols.
.ifndef complete_mz_stub
    .equ dos4gpath_variable, 0x0022
    .equ exe_suffix, 0x0031
    .equ dos4gw_filename, 0x0036
    .equ exec_error_text, 0x0041
    .equ unknown_errno_text, 0x0183
    .equ path_variables, 0x01be
    .equ errno_messages, 0x01c4
    .equ exit_hook_first, 0x01e4
    .equ exit_hook_shared, 0x01e6
    .equ exit_hook_final, 0x01e8
    .equ environ_pointer, 0x01f0
    .equ psp_segment, 0x01f6
    .equ stdout_stream, 0x022c
    .equ fullpath_buffer, 0x03ce
    .equ errno_value, 0x041e
    .equ doserrno_value, 0x0420

    .set terminate_process, ps_module_start + (0x052b - 0x0008)
    .set cstr_length, ps_module_start + (0x0586 - 0x0008)
    .set cstr_ncasecmp, ps_module_start + (0x059f - 0x0008)
    .set cstr_find_char, ps_module_start + (0x05ea - 0x0008)
    .set find_byte_in_buffer, ps_module_start + (0x0618 - 0x0008)
    .set check_file_access, ps_module_start + (0x0635 - 0x0008)
    .set get_current_directory, ps_module_start + (0x0658 - 0x0008)
    .set cstr_copy, ps_module_start + (0x06cf - 0x0008)
    .set cstr_concat, ps_module_start + (0x070e - 0x0008)
    .set execvpe_loader, ps_module_start + (0x0741 - 0x0008)
    .set write_cstr_to_stream, ps_module_start + (0x0838 - 0x0008)
    .set write_char_to_stream, ps_module_start + (0x0893 - 0x0008)
.endif

.equ path_variable_count, 2
.equ path_variable_bytes, 2 * path_variable_count
.equ max_path_length, 80
.equ command_tail_count, 0x80
.equ command_tail_start, command_tail_count + 1
.equ error_limit, 15
.equ end_of_file, -1
.equ line_feed, 10
.equ ascii_upper_a, 0x41
.equ ascii_lower_a, 0x61
.equ ascii_alphabet_span, 25
.equ launcher_frame_size, 0x88
.equ launcher_frame_bias, 0x80
.equ launcher_command_tail, -8
.equ launcher_argv, 0x78

ps_module_start:
# Return the explicit DOS4GPATH executable, a path search result, or dos4gw.exe.
find_dos4gw_path:
    push bx
    push dx
    push si
    push di
    mov ax, OFFSET FLAT:dos4gpath_variable
    call get_environment_value
    test ax, ax
    je .Lstart_path_search
    mov di, OFFSET FLAT:fullpath_buffer
    {store} mov si, ax
    push di

.Lcopy_path_environment:
    lodsb
    mov byte ptr [di], al
    inc di
    cmp al, 0
    jne .Lcopy_path_environment
    pop di
    {store} mov ax, di
    mov dx, OFFSET FLAT:exe_suffix
    call lowercase_path
    {store} mov ax, di
    call find_substring
    test ax, ax
    je .Lstart_path_search
    {store} mov ax, di
    jmp .Lpath_found

.Lstart_path_search:
    {store} xor si, si
    jmp .Lcheck_path_variables

.Lsearch_environment:
    mov ax, OFFSET FLAT:dos4gw_filename
    mov bx, OFFSET FLAT:fullpath_buffer
    mov dx, word ptr [si + path_variables]
    call search_environment_path
    cmp byte ptr [fullpath_buffer], 0
    je .Lnext_path_variable
    mov ax, OFFSET FLAT:fullpath_buffer
    jmp .Lpath_found

.Lnext_path_variable:
    inc si
    inc si

.Lcheck_path_variables:
    cmp si, path_variable_bytes
    jl .Lsearch_environment
    mov ax, OFFSET FLAT:dos4gw_filename

.Lpath_found:
    pop di
    pop si
    pop dx
    pop bx
    ret

# DX points to argv. Build four near-pointer argv slots and invoke the loader.
launcher_main:
    push bx
    push bp
    {store} mov bp, sp
    {noimm8s} sub sp, launcher_frame_size
    {noimm8s} sub bp, launcher_frame_bias
    {store} mov bx, dx
    call find_dos4gw_path
    mov word ptr [bp + launcher_argv], ax
    mov ax, word ptr [bx]
    mov word ptr [bp + launcher_argv + 2], ax
    lea ax, [bp + launcher_command_tail]
    lea dx, [bp + launcher_argv]
    call copy_psp_command_tail
    mov word ptr [bp + launcher_argv + 4], ax
    mov ax, word ptr [bp + launcher_argv]
    mov word ptr [bp + launcher_argv + 6], 0
    call execvp_loader
    mov ax, OFFSET FLAT:exec_error_text
    call puts_stdout
    mov ax, word ptr [bp + launcher_argv]
    call puts_stdout
    call get_errno_address
    {store} mov bx, ax
    mov ax, word ptr [bx]
    call get_errno_message
    call puts_stdout
    mov ax, 1
    jmp exit_with_hooks

# Look up the ASCIIZ name at DS:AX in the near environment pointer table.
get_environment_value:
    push bx
    push cx
    push dx
    push si
    push di
    push bp
    {store} mov bp, sp
    push ax
    mov si, word ptr [environ_pointer]
    test si, si
    je .Lenvironment_missing
    test ax, ax
    je .Lenvironment_missing
    call cstr_length
    {store} mov di, ax
    jmp .Lcheck_environment_entry

.Lcompare_environment_name:
    mov dx, word ptr [bp - 2]
    {store} mov ax, cx
    {store} mov bx, di
    call cstr_ncasecmp
    test ax, ax
    jne .Lnext_environment_entry
    {store} mov bx, cx
    {store} add bx, di
    cmp byte ptr [bx], 0x3d
    jne .Lnext_environment_entry
    lea ax, [di + 1]
    {store} add ax, cx
    jmp .Lenvironment_return

.Lnext_environment_entry:
    add si, 2

.Lcheck_environment_entry:
    mov cx, word ptr [si]
    test cx, cx
    jne .Lcompare_environment_name

.Lenvironment_missing:
    {store} xor ax, ax

.Lenvironment_return:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    ret

# Fold the ASCIIZ string at DS:AX to ASCII lowercase in place.
lowercase_path:
    push bx
    push dx
    {store} mov dx, ax
    {store} mov bx, ax

.Llowercase_character:
    mov al, byte ptr [bx]
    test al, al
    je .Llowercase_return
    sub al, ascii_upper_a
    cmp al, ascii_alphabet_span
    ja .Lnext_lowercase_character
    add al, ascii_lower_a
    mov byte ptr [bx], al

.Lnext_lowercase_character:
    inc bx
    jmp .Llowercase_character

.Llowercase_return:
    {store} mov ax, dx
    pop dx
    pop bx
    ret

# Find DS:DX within DS:AX and return its near address or zero.
find_substring:
    push bx
    push cx
    push si
    push di
    push es
    push bp
    {store} mov bp, sp
    sub sp, 6
    {store} mov cx, ax
    mov word ptr [bp - 6], dx
    {store} mov bx, dx
    cmp byte ptr [bx], 0
    je .Lsubstring_return
    cmp byte ptr [bx + 1], 0
    jne .Lmeasure_search_strings
    mov dl, byte ptr [bx]
    {store} xor dh, dh
    call cstr_find_char
    jmp .Lsubstring_return

.Lmeasure_search_strings:
    mov bx, 0xffff
    {store} xor dx, dx
    call find_byte_in_buffer
    mov word ptr [bp - 4], ax
    mov ax, word ptr [bp - 6]
    call cstr_length
    mov word ptr [bp - 2], ax

.Lcheck_remaining_haystack:
    mov bx, word ptr [bp - 4]
    {store} sub bx, cx
    cmp bx, word ptr [bp - 2]
    jl .Lsubstring_missing
    mov si, word ptr [bp - 6]
    {store} mov ax, cx
    {store} xor dh, dh
    mov dl, byte ptr [si]
    call find_byte_in_buffer
    {store} mov dx, ax
    test ax, ax
    je .Lsubstring_missing
    mov di, word ptr [bp - 6]
    mov cx, word ptr [bp - 2]
    mov bx, ds
    {store} mov si, ax
    mov es, bx
    repe cmpsb
    lahf
    test ah, 0x40
    je .Ladvance_substring_search
    {store} mov ax, dx
    jmp .Lsubstring_return

.Ladvance_substring_search:
    {store} mov cx, dx
    inc cx
    jmp .Lcheck_remaining_haystack

.Lsubstring_missing:
    {store} xor ax, ax

.Lsubstring_return:
    {store} mov sp, bp
    pop bp
    pop es
    pop di
    pop si
    pop cx
    pop bx
    ret

# Search for DS:AX via variable DS:DX; write the result to DS:BX.
search_environment_path:
    push cx
    push si
    push di
    push bp
    {store} mov bp, sp
    push ax
    {store} mov si, ax
    {store} mov di, dx
    mov word ptr [bp - 2], bx
    call get_errno_address
    {store} mov bx, ax
    mov cx, word ptr [bx]
    {store} mov ax, si
    {store} xor dx, dx
    call check_file_access
    test ax, ax
    jne .Lread_search_path
    mov bx, word ptr [bp - 2]
    cmp byte ptr [si], 0x5c
    je .Lappend_local_filename
    cmp byte ptr [si], 0x2e
    je .Lappend_local_filename
    cmp byte ptr [si], 0x2f
    je .Lappend_local_filename
    cmp byte ptr [si], 0
    je .Lprefix_current_directory
    cmp byte ptr [si + 1], 0x3a
    je .Lappend_local_filename

.Lprefix_current_directory:
    mov ax, word ptr [bp - 2]
    mov dx, max_path_length
    call get_current_directory
    mov ax, word ptr [bp - 2]
    call cstr_length
    mov bx, word ptr [bp - 2]
    {store} add bx, ax
    cmp byte ptr [bx - 1], 0x5c
    je .Lappend_local_filename
    mov byte ptr [bx], 0x5c
    inc bx

.Lappend_local_filename:
    {store} mov ax, bx
    {store} mov dx, si
    call cstr_copy
    {disp16} jmp .Lsearch_path_return

.Lread_search_path:
    {store} mov ax, di
    call get_environment_value
    {store} mov di, ax
    test ax, ax
    je .Lclear_search_result

.Lcheck_search_path:
    cmp byte ptr [di], 0
    je .Lclear_search_result
    mov bx, word ptr [bp - 2]

.Lcopy_path_component:
    cmp byte ptr [di], 0
    je .Lfinish_path_component
    cmp byte ptr [di], 0x3b
    je .Lfinish_path_component
    mov al, byte ptr [di]
    mov byte ptr [bx], al
    inc bx
    inc di
    jmp .Lcopy_path_component

.Lfinish_path_component:
    cmp bx, word ptr [bp - 2]
    je .Lnext_path_component
    cmp byte ptr [bx - 1], 0x5c
    je .Lappend_search_filename
    cmp byte ptr [bx - 1], 0x2f
    je .Lappend_search_filename
    cmp byte ptr [bx - 1], 0x3a
    je .Lappend_search_filename
    mov byte ptr [bx], 0x5c
    inc bx

.Lappend_search_filename:
    mov byte ptr [bx], 0
    {store} mov ax, bx
    {store} mov dx, si
    call cstr_concat
    mov ax, word ptr [bp - 2]
    {store} xor dx, dx
    call check_file_access
    test ax, ax
    jne .Lnext_path_component
    call get_errno_address
    {store} mov bx, ax
    mov word ptr [bx], cx
    jmp .Lsearch_path_return

.Lnext_path_component:
    cmp byte ptr [di], 0
    je .Lclear_search_result
    inc di
    jmp .Lcheck_search_path

.Lclear_search_result:
    mov bx, word ptr [bp - 2]
    mov byte ptr [bx], 0

.Lsearch_path_return:
    {store} mov sp, bp
    pop bp
    pop di
    pop si
    pop cx
    ret

# Copy the counted command tail into DS:AX, then terminate it with NUL.
copy_psp_command_tail:
    push bx
    push cx
    push dx
    push si
    push es
    {store} mov cx, ax
    mov si, command_tail_count
    mov es, word ptr [psp_segment]
    {store} mov bx, ax
    mov al, byte ptr es:[si]
    {store} xor ah, ah
    mov si, command_tail_start
    jmp .Lcheck_psp_tail_count

.Lcopy_psp_tail_character:
    dec ax
    mov dl, byte ptr es:[si]
    inc si
    mov byte ptr [bx], dl
    inc bx

.Lcheck_psp_tail_count:
    test ax, ax
    jne .Lcopy_psp_tail_character
    {store} mov ax, cx
    mov byte ptr [bx], 0
    pop es
    pop si
    pop dx
    pop cx
    pop bx
    ret

# Use the current environment with loader path DS:AX and argv DS:DX.
execvp_loader:
    push bx
    mov bx, word ptr [environ_pointer]
    call execvpe_loader
    pop bx
    ret

# Write the string at DS:AX and a newline to stdout.
puts_stdout:
    push dx
    mov dx, OFFSET FLAT:stdout_stream
    call write_cstr_to_stream
    {noimm8s} cmp ax, end_of_file
    je .Lputs_return
    mov ax, line_feed
    mov dx, OFFSET FLAT:stdout_stream
    call write_char_to_stream
    {noimm8s} cmp ax, line_feed
    jne .Lputs_return
    {store} xor ax, ax

.Lputs_return:
    pop dx
    ret

# The runtime shares these near accessors for the error state.
get_errno_address:
    mov ax, OFFSET FLAT:errno_value
    ret

get_doserrno_address:
    mov ax, OFFSET FLAT:doserrno_value
    ret

# Return the message for AX or the unknown-error message.
get_errno_message:
    push bx
    test ax, ax
    jl .Lunknown_errno
    {noimm8s} cmp ax, error_limit
    jle .Lknown_errno

.Lunknown_errno:
    mov ax, OFFSET FLAT:unknown_errno_text
    jmp .Lerrno_message_return

.Lknown_errno:
    {store} mov bx, ax
    shl bx, 1
    mov ax, word ptr [bx + errno_messages]

.Lerrno_message_return:
    pop bx
    ret

# Initial target of all three DGROUP exit hooks.
empty_exit_hook:
    ret

# Preserve the status and follow the two-stage exit-hook sequence.
exit_with_hooks:
    {store} mov dx, ax
    call word ptr [exit_hook_first]
    call word ptr [exit_hook_shared]
    {store} mov ax, dx
    {store} mov dx, ax
    call word ptr [exit_hook_shared]
    call word ptr [exit_hook_final]
    {store} mov ax, dx
    jmp terminate_process
ps_module_end:
