; WASM forms of the far driver copy in dpmi_audio_buffer.asm and the
; Windows probe and selector release in audio_driver_commands.asm.
; The driver returns the buffer offset in EDX. The caller's DS becomes
; the destination segment. Load the source selector after the callback.
.386p
.model flat
ifdef HMI_SPLIT
_TEXT segment byte public use32 'CODE'
assume cs:_TEXT
else
.code
endif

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
USE_HMIFAR equ 1
USE_HMIPROBE equ 1
USE_HMIDROP equ 1
endif

ifdef USE_HMIFAR
public copy_far_driver_interface_raw
copy_far_driver_interface_raw:
    save_driver_regs
    mov eax, 8
    lfs edi, fword ptr [ebp + 010h]
    mov dx, ds
    call fword ptr [ebp + 8]
    push ds
    push ds
    pop es
    mov edi, [ebp + 018h]
    lds esi, fword ptr [ebp + 010h]
    db 08bh, 0f2h ; MOV ESI, EDX, register-destination encoding.
    mov ecx, 06ah
    cld
    rep movsb
    pop ds
    return_to_driver

endif

ifdef USE_HMIPROBE
public probe_windows_driver_value
probe_windows_driver_value:
    save_driver_regs
    mov ax, 01600h
    int 02fh
    cmp ax, 0a03h
    mov eax, dword ptr [ebp + 014h]
    jne short probe_done
    nop
    nop
    nop
    nop
probe_done:
    return_to_driver

endif

ifdef USE_HMIDROP
public free_audio_selector
free_audio_selector:
    mov ax, ds
    mov gs, ax
    mov fs, ax
    mov es, ax
    save_driver_regs
    mov ax, 1
    mov bx, word ptr [ebp + 8]
    int 031h
    return_to_driver
endif
ifdef HMI_SPLIT
_TEXT ends
endif
end
