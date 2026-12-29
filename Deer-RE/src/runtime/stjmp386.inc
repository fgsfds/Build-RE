; Watcom jump buffer. Eight 32-bit fields precede six selectors.
save_ebx equ 0
save_ecx equ save_ebx + 4
save_edx equ save_ecx + 4
save_esi equ save_edx + 4
save_edi equ save_esi + 4
save_ebp equ save_edi + 4
save_ip  equ save_ebp + 4
save_sp  equ save_ip + 4
save_es  equ save_sp + 4
save_ds  equ save_es + 2
save_cs  equ save_ds + 2
save_fs  equ save_cs + 2
save_gs  equ save_fs + 2
save_ss  equ save_gs + 2

_setjmp_:
    mov [eax + save_ebx], ebx
    mov [eax + save_ecx], ecx
    mov [eax + save_edx], edx
    mov [eax + save_esi], esi
    mov [eax + save_edi], edi
    mov [eax + save_ebp], ebp
    pop dword ptr [eax + save_ip]
    mov [eax + save_sp], esp
    push dword ptr [eax + save_ip]
    store_selector save_es, es
    store_selector save_ds, ds
    store_selector save_cs, cs
    store_selector save_fs, fs
    store_selector save_gs, gs
    store_selector save_ss, ss
    sub eax, eax
    ret

longjmp_:
    push eax
    push edx
    mov dx, [eax + save_ss]
    mov eax, [eax + save_sp]
    call [___longjmp_handler]
    pop edx
    pop eax
    mov ss, [eax + save_ss]
    mov esp, [eax + save_sp]
    push dword ptr [eax + save_ip]
    or edx, edx
    jnz nonzero_result
    inc edx
nonzero_result:
    push edx
    mov ebx, [eax + save_ebx]
    mov ecx, [eax + save_ecx]
    mov esi, [eax + save_esi]
    mov edi, [eax + save_edi]
    mov ebp, [eax + save_ebp]
    ; A saved selector may no longer describe a readable segment.
    mov dx, [eax + save_es]
    verr dx
    jz valid_es
    sub edx, edx
valid_es:
    mov es, dx
    mov dx, [eax + save_fs]
    verr dx
    jz valid_fs
    sub edx, edx
valid_fs:
    mov fs, dx
    mov dx, [eax + save_gs]
    verr dx
    jz valid_gs
    sub edx, edx
valid_gs:
    mov gs, dx
    mov edx, [eax + save_edx]
    mov ds, [eax + save_ds]
    pop eax
    ret
