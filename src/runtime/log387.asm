; Natural, binary and common logarithms. The IF entries take ST(0).
; The C entries load a stack argument and discard it on return.
bits 32
extern __log87_err_
required __8087
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global log_, log2_, log10_
global IF@LOG, IF@DLOG, IF@LOG2, IF@DLOG2, IF@LOG10, IF@DLOG10
segment _TEXT

log_    equ natural
log2_   equ binary
log10_  equ common_log

IF@LOG:
IF@DLOG:
    mov al, 10
test_argument:
    ftst
    push ebp
    mov ebp, esp
    sub esp, 16
    fstsw word [ebp - 16]
    fwait
    mov ah, [ebp - 15]
    sahf
    ja positive
    mov [ebp - 8], eax
    fstp qword [ebp - 16]
    mov [ebp - 4], edx
    call __log87_err_
    mov al, 1
    jmp done

positive:
    cmp al, 11
    jne .check_binary
    fldlg2
    jmp .calculate
.check_binary:
    cmp al, 9
    jne .natural
    fld1
    jmp .calculate
.natural:
    fldln2
.calculate:
    fxch st1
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

natural:
    fld qword [esp + 4]
    call IF@LOG
    ret 8

common_log:
    fld qword [esp + 4]
    call IF@LOG10
    ret 8

binary:
    fld qword [esp + 4]
    call IF@LOG2
    ret 8
