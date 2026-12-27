IF@LOG:
IF@DLOG:
    mov al, 10
test_argument:
    ftst
    push ebp
    mov ebp, esp
    sub esp, 16
    fstsw word ptr [ebp - 16]
    fwait
    mov ah, [ebp - 15]
    sahf
    ja positive
    mov [ebp - 8], eax
    fstp qword ptr [ebp - 16]
    mov [ebp - 4], edx
    call __log87_err_
    mov al, 1
    jmp done

positive:
    cmp al, 11
    jne log_check_binary
    fldlg2
    jmp log_calculate
log_check_binary:
    cmp al, 9
    jne log_natural
    fld1
    jmp log_calculate
log_natural:
    fldln2
log_calculate:
    fxch st(1)
    fyl2x
    mov al, 0
done:
    mov esp, ebp
    pop ebp
    ret

IF@LOG2:
IF@DLOG2:
    mov al, 9
    jmp test_argument
IF@LOG10:
IF@DLOG10:
    mov al, 11
    jmp test_argument

log_:
    fld qword ptr [esp + 4]
    call IF@LOG
    ret 8

log10_:
    fld qword ptr [esp + 4]
    call IF@LOG10
    ret 8

log2_:
    fld qword ptr [esp + 4]
    call IF@LOG2
    ret 8
