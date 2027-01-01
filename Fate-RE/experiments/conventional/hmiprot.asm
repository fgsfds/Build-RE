; Resident HMI timer and driver interfaces for WASM and WLINK.
; The flat sources in src/runtime split these routines around C functions.
; Preserve their complete assembly entry points here. The two control writes
; and timer-vector constants overlap C slices in the exact build.
.386p
.model flat
.data
extrn _copied_driver_record:dword
extrn _dispatch_offset:dword
extrn _dispatch_selector:dword
extrn _dispatch_stack:dword
extrn _driver_records:dword
extrn _driver_selector:word
extrn _inside_timer_irq:word
extrn _irq_stack:dword
extrn _irq_stack_selector:dword
extrn _old_vector_offset:dword
extrn _old_vector_selector:dword
extrn _pit_programming_enabled:dword
extrn _real_mode_audio_registers:dword
extrn _saved_chain_eax:dword
extrn _saved_stack:dword
extrn _saved_stack_selector:dword
extrn _use_dpmi_vector:dword
ifdef HMI_SPLIT
; Only the start of the interrupt range takes dword alignment.
ifdef USE_SOSTIMER
_TEXT segment dword public use32 'CODE'
else
_TEXT segment byte public use32 'CODE'
endif
assume cs:_TEXT
else
.code
endif
extrn __GETDS:near

save_driver_regs macro
    push ebp
    db 08bh, 0ech ; MOV EBP, ESP, register-destination encoding.
    push esi
    push edi
    push ebx
    push ecx
    push fs
    push gs
    push es
endm

return_to_driver macro
    pop es
    pop gs
    pop fs
    pop ecx
    pop ebx
    pop edi
    pop esi
    pop ebp
    ret
endm

; The standalone link assembles all entries. The startup link selects
; complete groups separated by C functions in the resident driver.
ifndef HMI_SPLIT
USE_HMIMEM equ 1
USE_HMIFREE equ 1
USE_HMICOPY equ 1
USE_HMITABLE equ 1
USE_HMIREC equ 1
USE_HMIXCHG equ 1
USE_HMIBUF equ 1
USE_HMICMD11 equ 1
USE_SOSTIMER equ 1
USE_HMISET equ 1
USE_HMIRST equ 1
endif

ifdef USE_HMIMEM
; The DPMI lock and unlock functions take a base and size in word pairs.
public lock_memory_region_
lock_memory_region_:
    save_driver_regs
    mov cx, [ebp + 8]
    mov bx, [ebp + 0ah]
    mov di, [ebp + 0ch]
    mov si, [ebp + 0eh]
    mov ax, 00600h
    int 031h
    mov eax, 0
    jae short lock_memory_region_return
    nop
    nop
    nop
    nop
    mov eax, 1
lock_memory_region_return:
    return_to_driver

public unlock_memory_region_
unlock_memory_region_:
    save_driver_regs
    mov cx, [ebp + 8]
    mov bx, [ebp + 0ah]
    mov di, [ebp + 0ch]
    mov si, [ebp + 0eh]
    mov ax, 00601h
    int 031h
    mov eax, 0
    jae short unlock_memory_region_return
    nop
    nop
    nop
    nop
    mov eax, 1
unlock_memory_region_return:
    return_to_driver

; The allocator returns the selector and the base through separate parameters.
public allocate_driver_memory_
allocate_driver_memory_:
    save_driver_regs
    mov ax, 0
    mov cx, 1
    int 031h
    push eax
    mov word ptr [_driver_selector], ax
    push eax
    db 066h, 08bh, 0d8h ; MOV BX, AX, register-destination encoding.
    mov ax, 8
    db 066h, 033h, 0c9h ; XOR CX, CX, register-destination encoding.
    mov edx, dword ptr [ebp + 8]
    int 031h
    pop eax
    mov ax, 0501h
    db 033h, 0dbh ; XOR EBX, EBX, register-destination encoding.
    mov ecx, dword ptr [ebp + 8]
    add cx, 050h
    int 031h
    jae short allocate_driver_memory_store_handle_and_base
    nop
    nop
    nop
    nop
    pop eax
    mov eax, 0
    mov edx, 0
    jmp short allocate_driver_memory_return
    nop
    nop
    nop

allocate_driver_memory_store_handle_and_base:
    push ebx
    mov ebx, dword ptr [ebp + 0ch]
    mov word ptr [ebx], si
    mov word ptr [ebx + 2], di
    pop ebx
    pop eax
    push eax
    mov esi, dword ptr [ebp + 010h]
    mov word ptr [esi], cx
    mov word ptr [esi + 2], bx
    db 066h, 08bh, 0d1h ; MOV DX, CX, register-destination encoding.
    db 066h, 08bh, 0cbh ; MOV CX, BX, register-destination encoding.
    db 066h, 08bh, 0d8h ; MOV BX, AX, register-destination encoding.
    mov ax, 7
    int 031h
    movzx ecx, word ptr [_driver_selector]
    lar ecx, ecx
    shr ecx, 8
    or cx, 04000h
    mov bx, word ptr [_driver_selector]
    mov ax, 9
    int 031h
    pop eax
    db 033h, 0d2h ; XOR EDX, EDX, register-destination encoding.
    db 066h, 08bh, 0d0h ; MOV DX, AX, register-destination encoding.
    db 033h, 0c0h ; XOR EAX, EAX, register-destination encoding.

allocate_driver_memory_return:
    return_to_driver

public release_driver_memory_
release_driver_memory_:
    push eax
    mov ax, ds
    mov gs, ax
    pop eax
    save_driver_regs
    mov si, word ptr [ebp + 010h]
    mov di, word ptr [ebp + 012h]
    mov ax, 0502h
    int 031h
    mov ax, 1
    mov bx, word ptr [ebp + 0ch]
    int 031h
    return_to_driver

public get_driver_alias_
get_driver_alias_:
    save_driver_regs
    mov ax, 0
    mov cx, 1
    int 031h
    push eax
    push eax
    push eax
    push eax
    mov bx, word ptr [ebp + 0ch]
    mov ax, 6
    int 031h
    pop ebx
    mov ax, 7
    int 031h
    db 033h, 0dbh ; XOR EBX, EBX, register-destination encoding.
    mov bx, word ptr [ebp + 0ch]
    lsl edx, ebx
    mov ax, 8
    pop ebx
    db 033h, 0c9h ; XOR ECX, ECX, register-destination encoding.
    int 031h
    mov ax, 9
    pop ebx
    lar ecx, ebx
    shr ecx, 8
    or cx, 04008h
    int 031h
    pop edx
    db 033h, 0c0h ; XOR EAX, EAX, register-destination encoding.
    return_to_driver

endif

ifdef USE_HMIFREE
; Selector release also restores the segment registers.
public release_dos_buffer_
release_dos_buffer_:
    mov ax, ds
    mov gs, ax
    mov es, ax
    mov fs, ax
    save_driver_regs
    db 033h, 0c0h ; XOR EAX, EAX, register-destination encoding.
    mov ax, 0101h
    mov edx, [ebp + 8]
    int 031h
    return_to_driver

endif

ifdef USE_HMICOPY
; The driver returns the interface in EDX. Patch the four selectors in the copy.
public copy_far_driver_interface_
copy_far_driver_interface_:
    save_driver_regs
    mov eax, 8
    lfs edi, fword ptr [ebp + 010h]
    mov dx, ds
    call fword ptr [ebp + 8]
    push ds
    push es
    push ds
    pop es
    mov edi, dword ptr [ebp + 018h]
    lds esi, fword ptr [ebp + 010h]
    db 08bh, 0f2h ; MOV ESI, EDX, register-destination encoding.
    mov ecx, 06ah
    cld
    rep movsb
    pop es
    pop ds
    push ds
    push es
    push ds
    pop es
    mov edi, dword ptr [ebp + 018h]
    mov ds, [ebp + 014h]
    mov word ptr es:[edi + 044h], ds
    mov word ptr es:[edi + 04ch], ds
    mov word ptr es:[edi + 054h], ds
    mov word ptr es:[edi + 05ch], ds
    pop es
    pop ds
    return_to_driver

endif

ifdef USE_HMITABLE
public read_driver_command_table_
read_driver_command_table_:
    save_driver_regs
    push es
    mov eax, 2
    lfs edi, fword ptr [ebp + 010h]
    call fword ptr [ebp + 8]
    push ds
    push ds
    pop es
    mov edi, dword ptr [ebp + 018h]
    lds esi, fword ptr [ebp + 010h]
    db 08bh, 0f2h ; MOV ESI, EDX, register-destination encoding.
    mov ecx, 06ah
    cld
    rep movsb
    pop ds
    pop es
    push ds
    push es
    push ds
    pop es
    mov edi, dword ptr [ebp + 018h]
    mov ds, [ebp + 014h]
    mov word ptr es:[edi + 044h], ds
    mov word ptr es:[edi + 04ch], ds
    mov word ptr es:[edi + 054h], ds
    mov word ptr es:[edi + 05ch], ds
    pop es
    pop ds
    return_to_driver

endif

ifdef USE_HMIREC
; The driver table uses -1 for its last entry.
public copy_driver_record_
copy_driver_record_:
    save_driver_regs
    push ds
    push ds
    pop es
    mov edi, offset _copied_driver_record
    mov ebx, dword ptr [ebp + 8]
    lds esi, fword ptr [_driver_records]
    mov esi, dword ptr [esi + ebx*4]
    cmp esi, -1
    jne short copy_driver_record_copy_record
    nop
    nop
    nop
    nop
    db 033h, 0c0h ; XOR EAX, EAX, register-destination encoding.
    pop ds
    jmp short copy_driver_record_return
    nop
    nop
    nop
copy_driver_record_copy_record:
    mov ecx, 050h
    cld
    repne movsb
    pop ds
    mov eax, offset _copied_driver_record
copy_driver_record_return:
    return_to_driver

endif

ifdef USE_HMIXCHG
public allocate_exchange_block_
allocate_exchange_block_:
    save_driver_regs
    mov ax, 0100h
    mov ebx, dword ptr [ebp + 8]
    int 031h
    jae short allocate_exchange_block_store_allocation
    nop
    nop
    nop
    nop
    mov eax, 1
    jmp short allocate_exchange_block_return
    nop
    nop
    nop
allocate_exchange_block_store_allocation:
    mov esi, dword ptr [ebp + 0ch]
    mov word ptr [esi], dx
    mov esi, dword ptr [ebp + 010h]
    mov word ptr [esi], ax
    mov eax, 0
allocate_exchange_block_return:
    return_to_driver

endif

ifdef USE_HMIBUF
; Use the same register block for service 8107h and its 8108h counterpart.
public query_dpmi_buffer_
query_dpmi_buffer_:
    save_driver_regs
    mov esi, offset _real_mode_audio_registers
    mov dword ptr [esi + 01ch], 08107h
    mov dword ptr [esi + 014h], 0
    mov ax, word ptr [ebp + 8]
    mov word ptr [esi + 022h], ax
    mov dword ptr [esi], 0
    mov ax, 0300h
    mov bl, 04bh
    mov bh, 0
    mov cx, 0
    mov edi, offset _real_mode_audio_registers
    push ds
    pop es
    int 031h
    mov esi, offset _real_mode_audio_registers
    and word ptr [esi + 020h], 1
    jne short query_dpmi_buffer_failed
    nop
    nop
    nop
    nop
    mov eax, 0
    jmp short query_dpmi_buffer_return
    nop
    nop
    nop
query_dpmi_buffer_failed:
    mov eax, 1
query_dpmi_buffer_return:
    return_to_driver

public free_dpmi_buffer_
free_dpmi_buffer_:
    save_driver_regs
    mov esi, offset _real_mode_audio_registers
    mov dword ptr [esi + 01ch], 08108h
    mov dword ptr [esi + 014h], 0
    mov ax, word ptr [ebp + 8]
    mov word ptr [esi + 022h], ax
    mov dword ptr [esi], 0
    mov ax, 0300h
    mov bl, 04bh
    mov bh, 0
    mov cx, 0
    mov edi, offset _real_mode_audio_registers
    push ds
    pop es
    int 031h
    return_to_driver

public map_dpmi_buffer_
map_dpmi_buffer_:
    save_driver_regs
    mov ax, 0800h
    mov bx, word ptr [ebp + 0ah]
    mov cx, word ptr [ebp + 8]
    mov si, 0
    mov di, 04000h
    int 031h
    db 066h, 08bh, 0c3h ; MOV AX, BX, register-destination encoding.
    shl eax, 010h
    db 066h, 08bh, 0c1h ; MOV AX, CX, register-destination encoding.
    return_to_driver

endif

ifdef USE_HMICMD11
public driver_command_11_
driver_command_11_:
    save_driver_regs
    push esi
    push es
    mov ax, 0bh
    lfs edi, fword ptr [ebp + 010h]
    call fword ptr [ebp + 8]
    pop es
    pop esi
    return_to_driver

endif

ifdef USE_SOSTIMER
ifdef HMI_SPLIT
; First instruction of the locked range, sharing the IRQ alignment.
public audio_empty_range_stub_64cfc_
audio_empty_range_stub_64cfc_:
    ret
endif
; The IRQ enters on the interrupted stack and switches to the private stack.
public timer_irq_
timer_irq_:
    push ax
    mov ax, 020h
    out 020h, al
    pop ax
    push ds
    call __GETDS
    cmp word ptr [_inside_timer_irq], 1
    je short timer_irq_return_from_irq
    nop
    nop
    nop
    nop
    sti
    push ax
    mov ax, 020h
    out 020h, al
    pop ax
    mov word ptr [_inside_timer_irq], 1
    mov dword ptr [_saved_stack], esp
    mov word ptr [_saved_stack_selector], ss
    lss esp, fword ptr [_irq_stack]
    pushad
    push es
    push fs
    push gs
    push ds
    pop es
    mov dword ptr [_dispatch_stack], esp
    call dword ptr [_dispatch_offset]
    pop gs
    pop fs
    pop es
    popad
    lss esp, fword ptr [_saved_stack]
    mov word ptr [_inside_timer_irq], 0

timer_irq_return_from_irq:
    pop ds
    iretd

endif

ifdef USE_HMISET
ifdef HMI_SPLIT
extrn timer_irq_:near
endif
; The DOS and DPMI paths both point to the real IRQ entry.
public install_timer_vector_
install_timer_vector_:
    save_driver_regs
    mov edi, dword ptr [ebp + 0ch]
    mov dword ptr [_dispatch_offset], edi
    mov word ptr [_dispatch_selector], ds
    mov word ptr [_irq_stack_selector], ds
    cmp dword ptr [_pit_programming_enabled], 0
    je near ptr install_timer_vector_restore_registers
    mov dx, 021h
    in al, dx
    or al, 1
    out dx, al
    cmp dword ptr [_use_dpmi_vector], 0
    je short install_timer_vector_install_dos_vector
    nop
    nop
    nop
    nop
    mov ax, 0204h
    mov bl, 8
    int 031h
    mov dword ptr [_old_vector_offset], edx
    mov word ptr [_old_vector_selector], cx
    mov ax, 0205h
    mov bl, 8
    mov edx, offset timer_irq_
    mov cx, cs
    int 031h
    jmp short install_timer_vector_program_initial_divisor
    nop
    nop
    nop

install_timer_vector_install_dos_vector:
    mov ax, 03508h
    int 021h
    mov dword ptr [_old_vector_offset], ebx
    mov word ptr [_old_vector_selector], es
    push ds
    db 066h, 033h, 0c0h ; XOR AX, AX register-destination encoding.
    mov es, ax
    mov ax, 02508h
    mov edx, offset timer_irq_
    push cs
    pop ds
    int 021h
    pop ds

install_timer_vector_program_initial_divisor:
    mov dx, 043h
    mov al, 036h
    out dx, al
    mov dx, 040h
    mov eax, dword ptr [ebp + 8]
    out dx, al
    db 08ah, 0c4h ; MOV AL, AH register-destination encoding.
    out dx, al
    mov dx, 021h
    in al, dx
    and al, 0feh
    out dx, al

install_timer_vector_restore_registers:
    return_to_driver

endif

ifdef USE_HMIRST
public restore_timer_vector_
restore_timer_vector_:
    save_driver_regs
    cmp dword ptr [_pit_programming_enabled], 0
    je short restore_timer_vector_restore_registers
    nop
    nop
    nop
    nop
    mov dx, 021h
    in al, dx
    or al, 1
    out dx, al
    cmp dword ptr [_use_dpmi_vector], 0
    je short restore_timer_vector_restore_dos_vector
    nop
    nop
    nop
    nop
    mov ax, 0205h
    mov bl, 8
    mov cx, word ptr [_old_vector_selector]
    mov edx, dword ptr [_old_vector_offset]
    int 031h
    jmp short restore_timer_vector_reset_divisor
    nop
    nop
    nop

restore_timer_vector_restore_dos_vector:
    push ds
    mov ax, 02508h
    mov cx, word ptr [_old_vector_selector]
    mov edx, dword ptr [_old_vector_offset]
    mov ds, cx
    int 021h
    pop ds

restore_timer_vector_reset_divisor:
    mov dx, 040h
    mov ax, 0
    out dx, al
    out dx, al
    mov dx, 021h
    in al, dx
    and al, 0feh
    out dx, al

restore_timer_vector_restore_registers:
    return_to_driver

; Leave our stack and reconstruct the interrupted far return.
public chain_original_timer_
chain_original_timer_:
    cmp dword ptr [_pit_programming_enabled], 0
    je short chain_original_timer_return_without_chaining
    nop
    nop
    nop
    nop
    mov word ptr [_inside_timer_irq], 0
    mov esp, dword ptr [_dispatch_stack]
    pop gs
    pop fs
    pop es
    popad
    lss esp, fword ptr [_saved_stack]
    mov dword ptr [_saved_chain_eax], eax
    pop eax
    mov word ptr [_dispatch_stack], ax
    push eax
    push eax
    mov eax, dword ptr [_old_vector_offset]
    mov dword ptr [esp], eax
    mov eax, dword ptr [_old_vector_selector]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [_saved_chain_eax]
    push eax
    mov ax, word ptr [_dispatch_stack]
    mov ds, ax
    pop eax
    retf

chain_original_timer_return_without_chaining:
    ret
endif
ifdef HMI_SPLIT
_TEXT ends
endif
end
