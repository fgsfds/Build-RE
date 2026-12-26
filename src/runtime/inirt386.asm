; Watcom DOS initialization and finalization tables. Each entry consists of
; a state byte, a priority byte and a near callback. State 2 means completed.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
segment XIB   public use32 class=DATA align=2
segment XI    public use32 class=DATA align=2
segment XIE   public use32 class=DATA align=2
segment YIB   public use32 class=DATA align=2
segment YI    public use32 class=DATA align=2
segment YIE   public use32 class=DATA align=2
group DGROUP _DATA XIB XI XIE YIB YI YIE
global __InitRtns, __FiniRtns
segment _TEXT

; Run the lowest remaining priority at or below AL. Later ties run first.
__InitRtns:
    push esi
    push edi
    push ebx
    push edx
    push es
    mov edx, eax
.restart:
    ds mov esi, init_begin
    ds mov edi, init_end
    mov ebx, edi
    mov al, dl
.scan:
    cmp esi, edi
    jae .invoke
    cmp byte [esi], 2
    je .next
    cmp [esi + 1], al
    ja .next
    mov ebx, esi
    mov al, [esi + 1]
.next:
    add esi, 6
    jmp .scan
.invoke:
    cmp ebx, edi
    je .done
    mov eax, [ebx + 2]
    or eax, eax
    je .mark
    push ds
    pop es
    push edx
    call eax
    pop edx
.mark:
    mov byte [ebx], 2
    jmp .restart
.done:
    pop es
    pop edx
    pop ebx
    pop edi
    pop esi
    ret

; Process entries at or above AL from highest priority down. Mark entries
; above the upper limit in DL as completed without calling them.
__FiniRtns:
    push esi
    push edi
    push ebx
    push es
    mov dh, dl
    mov dl, al
.restart:
    ds mov esi, fini_begin
    ds mov edi, fini_end
    mov ebx, edi
    mov al, dl
.scan:
    cmp esi, edi
    jae .invoke
    cmp byte [esi], 2
    je .next
    cmp al, [esi + 1]
    ja .next
    mov ebx, esi
    mov al, [esi + 1]
.next:
    add esi, 6
    jmp .scan
.invoke:
    cmp ebx, edi
    je .done
    cmp al, dh
    ja .mark
    mov eax, [ebx + 2]
    or eax, eax
    je .mark
    push ds
    pop es
    push edx
    call eax
    pop edx
.mark:
    mov byte [ebx], 2
    jmp .restart
.done:
    pop es
    pop ebx
    pop edi
    pop esi
    ret

segment XIB
init_begin:
segment XIE
init_end:
segment YIB
fini_begin:
segment YIE
fini_end:
