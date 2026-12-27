; Watcom 10.5 protected-mode startup. Adapted from Fate-RE d5d6f048,
; src/runtime/cstart.asm and getds.asm. This version uses CLIB3R's OMF
; symbols, extender globals, group order and two CODE segments.
bits 32
; Keep the SDK's external declarations, including the unused handler names.
required __CMain, __InitRtns, __FiniRtns, __DOSseg__, _edata, _end
required __dynend, __curbrk, __psp, __osmajor, __osminor, __STACKLOW, __STACKTOP
required __child, __no87, __Extender, __ExtenderSubtype, __Envptr, __Envseg
required __FPE_handler, ___FPE_handler, __LpCmdLine, __LpPgmName

segment _TEXT      public use32 class=CODE    align=4
segment _DATA      public use32 class=DATA    align=4
segment BEGTEXT    public use32 class=CODE    align=16
segment _NULL      public use32 class=BEGDATA align=16
segment _AFTERNULL public use32 class=BEGDATA align=2
segment CONST      public use32 class=DATA    align=2
segment TIB        public use32 class=DATA    align=1
segment TI         public use32 class=DATA    align=1
segment TIE        public use32 class=DATA    align=1
segment XIB        public use32 class=DATA    align=2
segment XI         public use32 class=DATA    align=2
segment XIE        public use32 class=DATA    align=2
segment YIB        public use32 class=DATA    align=2
segment YI         public use32 class=DATA    align=2
segment YIE        public use32 class=DATA    align=2
segment DATA       public use32 class=DATA    align=2
segment _BSS       public use32 class=BSS     align=2
segment STACK      stack  use32 class=STACK   align=16
group DGROUP STACK _BSS YIE YI YIB XIE XI XIB TIE TI TIB DATA CONST _AFTERNULL _NULL _DATA

global ___begtext, __nullarea, __start_TI, __end_TI
global __GDAptr, __D16Infoseg, __x386_zero_base_selector
global _cstart_, __exit_, __do_exit_with_msg__, __GETDS

segment BEGTEXT
null_call:
    int3
    jmp short null_call
___begtext:
    align 16, nop

segment _NULL
__nullarea: db 1, 1, 1, 0

segment TIB
__start_TI:
segment TIE
__end_TI:

segment STACK
    resb 4096

segment _DATA
__GDAptr:                  dd 0
__D16Infoseg:              dw 0x20
__x386_zero_base_selector: dw 0

segment _TEXT
..start:
_cstart_:
    jmp short .initialize
    db "WATCOM C/C++32 Run-Time system. (c) Copyright by "
    db "WATCOM International Corp. 1988-1995. All rights reserved."
    lea eax, [byte eax + 0]
    dd ___begtext
console_name:
    db "con", 0

_cstart_.initialize:
    sti
    and esp, 0xfffffffc
    mov ebx, esp
    mov dword [__STACKTOP], ebx
    mov dword [__curbrk], ebx
    mov ax, 0x24
    mov word [__psp], ax
    mov ebx, 0x50484152
    sub eax, eax
    mov ah, 0x30
    int 0x21
    mov byte [__osmajor], al
    mov byte [__osminor], ah
    mov ecx, eax
    sub esi, esi
    mov edi, 0x81
    shr eax, 0x10
    cmp ax, 0x4458
    jne short .check_codebuilder
    sub bl, 0x30
    mov al, bl
    mov ah, 0
    push eax
    o16 mov es, word [__psp]
    mov ebx, dword es:[0x5c]
    add ebx, 0xfff
    and ebx, 0xfffff000
    mov dword [__curbrk], ebx
    shr ebx, 0xc
    mov ax, ds
    mov es, eax
    mov ah, 0x4a
    int 0x21
    pop eax
    mov bx, ds
    mov cx, 0x2c
    jmp short .join_extender_init

.check_codebuilder:
    cmp ax, 0x4243
    jne short .probe_dos4g
    mov dword [__GDAptr], edx
    mov esi, edx
    mov edx, dword [esi + 0x1c]
    mov ebx, esp
    sub ebx, edx
    mov ah, 0x4a
    int 0x21
    mov bx, ds
    o16 mov word [__psp], ds
    mov eax, dword [esi + 0x10]
    add edi, eax
    sub esi, esi
    mov si, word [eax + 0x2c]
    shl esi, 4
    mov cx, ds
    mov al, 9
    mov ah, 0

.join_extender_init:
    jmp short .record_extender_state

.probe_dos4g:
    mov dx, 0x78
    mov ax, 0xff00
    int 0x21
    cmp al, 0
    je short .fallback_selectors
    mov ax, gs
    cmp ax, 0
    je short .read_data_selector_base
    mov word [__D16Infoseg], ax

.read_data_selector_base:
    mov ax, 6
    mov bx, ds
    int 0x31
    mov al, 1
    mov ah, 0
    or dx, cx
    je short .record_psp_selector
    mov ah, 1

.record_psp_selector:
    o16 mov word [__psp], es
    db 0x66                       ; Read CX with the size prefix before ES.
    mov ecx, [es:0x2c]
    jmp short .record_extender_state

.fallback_selectors:
    mov dx, ds
    mov cx, 0x24
    mov ds, ecx
    mov cx, 0x2c
    mov ds, edx
    mov bx, 0x17
    mov al, 0
    mov ah, 0

.record_extender_state:
    mov byte [__Extender], al
    mov byte [__ExtenderSubtype], ah
    mov es, ebx
    db 0x66                       ; Operand size precedes ES.
    mov word es:[ds_selector], ds
    mov dword [__Envptr], esi
    mov word [__Envseg], cx
    push esi
    o16 mov es, word [__psp]
    ds mov edx, _end wrt DGROUP
    add edx, 0xf
    and dl, 0xf0
    sub ecx, ecx
    mov cl, byte es:[edi - 1]
    cld
    mov al, 0x20
    repe scasb
    lea esi, [edi - 1]
    mov edi, edx
    mov bx, es
    mov dx, ds
    mov ds, ebx
    mov es, edx
    je short .terminate_command_line
    inc ecx
    rep movsb

.terminate_command_line:
    sub al, al
    stosb
    stosb
    pop esi
    dec edi
    push edi
    push edx
    db 0x26                       ; ES precedes the operand-size prefix.
    o16 mov ds, word [__Envseg]
    sub ebp, ebp

.check_environment_entry:
    mov eax, dword [esi]
    or eax, 0x20202020
    cmp eax, 0x37386f6e
    jne short .skip_environment_entry
    cmp byte [esi + 4], 0x3d
    jne short .skip_environment_entry
    inc ebp

.skip_environment_entry:
    cmp byte [esi], 0
    lodsb
    jne short .skip_environment_entry
    cmp byte [esi], 0
    jne short .check_environment_entry
    lodsb
    inc esi
    inc esi

.copy_program_path:
    cmp byte [esi], 0
    movsb
    jne short .copy_program_path
    pop ds
    pop esi
    mov ebx, esp
    mov word [__no87], bp
    ; EDI points beyond the command line and program path.
    mov dword [__STACKLOW], edi
    mov dword [__dynend], ebx
    ds mov ecx, _end wrt DGROUP
    ds mov edi, _edata wrt DGROUP
    sub ecx, edi
    cmp byte [__Extender], 1
    jne short .clear_bss
    cmp ecx, 0x1000
    jbe short .clear_bss
    mov ecx, 0x1000

.clear_bss:
    mov dl, cl
    shr ecx, 2
    sub eax, eax
    rep stosd
    mov cl, dl
    and cl, 3
    rep stosb
    ds mov eax, _end wrt DGROUP
    add eax, 0xf
    and al, 0xf0
    mov dword [__LpCmdLine], eax
    mov dword [__LpPgmName], esi
    mov eax, 0xff
    call __InitRtns
    sub ebp, ebp
    call __CMain
__exit_:
    jmp short __do_exit_with_msg__.terminate_process

__do_exit_with_msg__:
    push edx
    push eax
    mov edx, console_name
    mov ax, 0x3d01
    int 0x21
    mov bx, ax
    pop edx
    mov esi, edx
    cld

.find_message_end:
    lodsb
    cmp al, 0
    jne short .find_message_end
    mov ecx, esi
    sub ecx, edx
    dec ecx
    mov ah, 0x40
    int 0x21
    pop eax

.terminate_process:
    push eax
    mov eax, 0
    mov edx, 0xff
    call __FiniRtns
    pop eax
    mov ah, 0x4c
    int 0x21
    lea eax, [byte eax + 0]

__GETDS:
    db 0x66                       ; Prefix order as for ES above.
    mov ds, [cs:ds_selector]
    ret
ds_selector: dw 0
