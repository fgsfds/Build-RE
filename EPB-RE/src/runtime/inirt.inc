; Adapted from Fate-RE 59df3ddd, experiments/conventional/inirt386.asm.
DONE equ 2
RECORD_SIZE equ 6

; Initializers run in ascending priority up to DL. Re-scan after
; each call so callbacks can complete other entries.
__InitRtns:
    push esi
    push edi
    push ebx
    push edx
    push es
    mov edx,eax
restart_init:
    LOAD_BOUND esi, start_XIB
    LOAD_BOUND edi, start_XIE
    mov ebx,edi
    mov al,dl
scan_init:
    cmp esi,edi
    jae short run_init
    cmp byte ptr [esi],DONE
    je short next_init
    cmp byte ptr [esi+1],al
    ja short next_init
    mov ebx,esi
    mov al,[esi+1]
next_init:
    add esi,RECORD_SIZE
    jmp short scan_init
run_init:
    cmp ebx,edi
    je short init_exit
    mov eax,[ebx+2]
    or eax,eax
    je short init_done
    push ds
    pop es
    push edx
    call eax
    pop edx
init_done:
    mov byte ptr [ebx],DONE
    jmp short restart_init
init_exit:
    pop es
    pop edx
    pop ebx
    pop edi
    pop esi
    ret

; Finalizers run in descending priority. Mark entries above the
; upper limit done without dispatching them.
__FiniRtns:
    push esi
    push edi
    push ebx
    push es
    mov dh,dl
    mov dl,al
restart_fini:
    LOAD_BOUND esi, start_YIB
    LOAD_BOUND edi, start_YIE
    mov ebx,edi
    mov al,dl
scan_fini:
    cmp esi,edi
    jae short run_fini
    cmp byte ptr [esi],DONE
    je short next_fini
    cmp al,byte ptr [esi+1]
    ja short next_fini
    mov ebx,esi
    mov al,[esi+1]
next_fini:
    add esi,RECORD_SIZE
    jmp short scan_fini
run_fini:
    cmp ebx,edi
    je short fini_exit
    cmp al,dh
    ja short fini_done
    mov eax,[ebx+2]
    or eax,eax
    je short fini_done
    push ds
    pop es
    push edx
    call eax
    pop edx
fini_done:
    mov byte ptr [ebx],DONE
    jmp short restart_fini
fini_exit:
    pop es
    pop ebx
    pop edi
    pop esi
    ret
