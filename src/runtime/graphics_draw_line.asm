; Select the major axis and call the active device's line kernel.
BITS 32
ORG 0x71d0f

execute_graphics_line_kernel equ 0x73988
end_graphics_device equ 0x7005b
screen_pixel_mask equ 0x2891f2
screen_selector equ 0x2891f0
screen_address equ 0x2891ec

dispatch_device_line:
    times 0x3e db 0 ; supplied by matching C

dispatch_device_line_tail:
    times 2 db 0 ; C supplies the register operation.
    times 3 db 0 ; C supplies the left-step callback.
    times 2 db 0 ; supplied by matching C
.positive_x:
    times 3 db 0 ; supplied by matching C
.choose_y_step:
dispatch_device_line_tail_after_c_branch:
    mov ebx, dword [ebp - 0xc]
    sub ebx, dword [ebp - 0x10]
    test bx, bx
    jge short .positive_y
    times 2 db 0 ; C supplies the register operation.
    times 3 db 0 ; C supplies the up-step callback.
    jmp short .double_deltas
.positive_y:
    times 3 db 0 ; C supplies the down-step callback.
.double_deltas:
    mov edi, ebx
    add edi, ebx
    mov dword [ebp - 8], edi
    mov edi, edx
    add edi, edx
    cmp dx, bx
    jge short .x_major
    push esi
    push eax
    push ecx
    times 3 db 0 ; C supplies the register operation.
    times 5 db 0 ; C supplies the line argument setup.
    jmp short .draw
.x_major:
    push esi
    push ecx
    times 5 db 0 ; C supplies the line argument setup.
    push eax
    times 3 db 0 ; C supplies the register operation.
.draw:
    movsx ebx, word [screen_pixel_mask]
    push eax
    times 7 db 0 ; supplied by matching C
    mov dx, word [screen_selector]
    push eax
    times 4 db 0 ; C supplies the signed line argument.
    mov eax, dword [screen_address]
    call execute_graphics_line_kernel
    call end_graphics_device
    leave
    pop edi
    pop esi
    ret 8
