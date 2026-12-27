; Watcom 10.5 protected-mode startup for NASM and WASM.
; Adapted from Fate-RE 2cac815c, src/runtime/crtentry.inc.
; Use the DOS extender to find the PSP, initialize the process, then
; dispatch the runtime initializers and C entry point.
_cstart_:
    jmp short initialize
    db "WATCOM C/C++32 Run-Time system. (c) Copyright by "
    db "WATCOM International Corp. 1988-1995. All rights reserved."
    ALIGN_ENTRY
    dd ___begtext
console_name:
    db "con", 0

initialize:
    sti
    and esp, 0fffffffch
    mov ebx, esp
    mov dword ptr [__STACKTOP], ebx
    mov dword ptr [__curbrk], ebx
    mov ax, 024h
    mov word ptr [__psp], ax
    mov ebx, 050484152h
    sub eax, eax
    mov ah, 030h
    int 021h
    mov byte ptr [__osmajor], al
    mov byte ptr [__osminor], ah
    mov ecx, eax
    sub esi, esi
    mov edi, 081h
    shr eax, 010h
    cmp ax, 04458h
    jne short check_codebuilder
    sub bl, 030h
    mov al, bl
    mov ah, 0
    push eax
    LOAD_SEG es, [__psp]
    mov ebx, dword ptr es:[05ch]
    add ebx, 0fffh
    and ebx, 0fffff000h
    mov dword ptr [__curbrk], ebx
    shr ebx, 0ch
    mov ax, ds
    mov es, ax
    mov ah, 04ah
    int 021h
    pop eax
    mov bx, ds
    mov cx, 02ch
    jmp short join_extender_init

check_codebuilder:
    cmp ax, 04243h
    jne short probe_dos4g
    mov dword ptr [__GDAptr], edx
    mov esi, edx
    mov edx, dword ptr [esi + 01ch]
    mov ebx, esp
    sub ebx, edx
    mov ah, 04ah
    int 021h
    mov bx, ds
    STORE_SEG [__psp], ds
    mov eax, dword ptr [esi + 010h]
    add edi, eax
    sub esi, esi
    mov si, word ptr [eax + 02ch]
    shl esi, 4
    mov cx, ds
    mov al, 9
    mov ah, 0

join_extender_init:
    jmp short record_extender_state

probe_dos4g:
    mov dx, 078h
    mov ax, 0ff00h
    int 021h
    cmp al, 0
    je short fallback_selectors
    mov ax, gs
    cmp ax, 0
    je short read_data_selector_base
    mov word ptr [__D16Infoseg], ax

read_data_selector_base:
    mov ax, 6
    mov bx, ds
    int 031h
    mov al, 1
    mov ah, 0
    or dx, cx
    je short record_psp_selector
    mov ah, 1

record_psp_selector:
    STORE_SEG [__psp], es
    READ_PSP_ENV
    jmp short record_extender_state

fallback_selectors:
    mov dx, ds
    mov cx, 024h
    mov ds, cx
    mov cx, 02ch
    mov ds, dx
    mov bx, 017h
    mov al, 0
    mov ah, 0

record_extender_state:
    mov byte ptr [__Extender], al
    mov byte ptr [__ExtenderSubtype], ah
    mov es, bx
    SAVE_DS
    mov dword ptr [__Envptr], esi
    mov word ptr [__Envseg], cx
    push esi
    LOAD_SEG es, [__psp]
    LOAD_BOUND edx, _end
    add edx, 0fh
    and dl, 0f0h
    sub ecx, ecx
    mov cl, byte ptr es:[edi - 1]
    cld
    mov al, 020h
    repe scasb
    lea esi, [edi - 1]
    mov edi, edx
    mov bx, es
    mov dx, ds
    mov ds, bx
    mov es, dx
    je short terminate_command_line
    inc ecx
    rep movsb

terminate_command_line:
    sub al, al
    stosb
    stosb
    pop esi
    dec edi
    push edi
    push edx
    db 026h                       ; ES precedes the operand-size prefix.
    LOAD_SEG ds, [__Envseg]
    sub ebp, ebp

check_environment_entry:
    mov eax, dword ptr [esi]
    or eax, 020202020h
    cmp eax, 037386f6eh
    jne short skip_environment_entry
    cmp byte ptr [esi + 4], 03dh
    jne short skip_environment_entry
    inc ebp

skip_environment_entry:
    cmp byte ptr [esi], 0
    lodsb
    jne short skip_environment_entry
    cmp byte ptr [esi], 0
    jne short check_environment_entry
    lodsb
    inc esi
    inc esi

copy_program_path:
    cmp byte ptr [esi], 0
    movsb
    jne short copy_program_path
    pop ds
    pop esi
    mov ebx, esp
    mov word ptr [__no87], bp
    ; EDI points beyond the command line and program path.
    mov dword ptr [__STACKLOW], edi
    mov dword ptr [__dynend], ebx
    LOAD_BOUND ecx, _end
    LOAD_BOUND edi, _edata
    sub ecx, edi
    cmp byte ptr [__Extender], 1
    jne short clear_bss
    cmp ecx, 01000h
    jbe short clear_bss
    mov ecx, 01000h

clear_bss:
    mov dl, cl
    shr ecx, 2
    sub eax, eax
    rep stosd
    mov cl, dl
    and cl, 3
    rep stosb
    LOAD_BOUND eax, _end
    add eax, 0fh
    and al, 0f0h
    mov dword ptr [__LpCmdLine], eax
    mov dword ptr [__LpPgmName], esi
    mov eax, 0ffh
    call __InitRtns
    sub ebp, ebp
    call __CMain

__exit_:
    jmp short terminate_process

__do_exit_with_msg__:
    push edx
    push eax
    LOAD_CONSOLE edx
    mov ax, 03d01h
    int 021h
    mov bx, ax
    pop edx
    mov esi, edx
    cld

find_message_end:
    lodsb
    cmp al, 0
    jne short find_message_end
    mov ecx, esi
    sub ecx, edx
    dec ecx
    mov ah, 040h
    int 021h
    pop eax

terminate_process:
    push eax
    mov eax, 0
    mov edx, 0ffh
    call __FiniRtns
    pop eax
    mov ah, 04ch
    int 021h
    ALIGN_ENTRY
