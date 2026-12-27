; Watcom CLIB3R, CHIPD32. Checked x87 division for the Pentium FDIV erratum.
; Recover the operands at extended precision, test the divisor and scale
; both operands by the same factor when the lookup index is affected.
bits 32
segment _TEXT   public use32 class=CODE  align=4
segment _DATA   public use32 class=DATA  align=2
segment DATA32  public use32 class=DATA  align=4
segment CONST32 public use32 class=CONST align=4
segment BSS32   public use32 class=BSS   align=4
group DGROUP DATA32 BSS32 CONST32 _DATA

global __fdiv_fpr, __fdiv_chk, __fdiv_m32, __fdiv_m64, __fdiv_m32r, __fdiv_m64r

segment DATA32
; Index with the four bits following the explicit integer bit.
bad_divisors: db 0,1,0,0, 4,0,0,7, 0,0,10,0, 0,13,0,0
scale_down:   dd 0.9375
scale_up:     dd 1.0625
normalize:    dd 0x5f000000             ; 2^63

; Eight encodings per ST(i), including the two invalid forms.
dispatch:
%macro row 1
    dd div_top_%1, invalid_a_%1, reverse_top_%1, invalid_b_%1
    dd div_reg_%1, div_pop_%1, reverse_reg_%1, reverse_pop_%1
%endmacro
%assign i 0
%rep 8
    row i
%assign i i+1
%endrep

segment _TEXT
; Each extended operand occupies a 12-byte slot. The CALL to the
; common routine pushes another four bytes below this frame.
frame_size equ 44
divisor    equ 0
dividend   equ 12
saved_reg  equ 32
saved_cw   equ 28                       ; offsets inside fdiv_main_routine
working_cw equ 32

%macro extended_precision 0
    fnstcw [esp + saved_cw]
    mov eax, [esp + saved_cw]
    or eax, 0x033f                     ; mask exceptions, extended precision
    and eax, 0xf3ff                    ; round to nearest
    mov [esp + working_cw], eax
    fldcw [esp + working_cw]
%endmacro

%macro scaled_divide 1
    fmul dword [%1]
    fxch st1
    fmul dword [%1]
    fxch st1
    fldcw [esp + saved_cw]
    fdivp st1, st0
    ret
%endmacro

fdiv_main_routine:
    fld tword [esp + 4 + dividend]
    fld tword [esp + 4 + divisor]
.check:
    mov eax, [esp + 4 + divisor + 4]
    add eax, eax
    jnc near .not_normal
    xor eax, 0x0e000000
    test eax, 0x0e000000
    jz short .lookup
    fdivp st1, st0
    ret
.lookup:
    shr eax, 28
    cmp byte [bad_divisors + eax], 0
    jne short .candidate
    fdivp st1, st0
    ret
.candidate:
    mov eax, [esp + 4 + divisor + 8]
    and eax, 0x7fff
    jz short .plain
    cmp eax, 0x7fff
    je short .plain
    extended_precision
    mov eax, [esp + 4 + dividend + 8]
    and eax, 0x7fff
    cmp eax, 1
    je short .small_dividend
    scaled_divide scale_down
.small_dividend:
    scaled_divide scale_up

.not_normal:
    mov eax, [esp + 4 + divisor]
    or eax, [esp + 4 + divisor + 4]
    jnz short .nonzero
.plain:
    fdivp st1, st0
    ret
.nonzero:
    mov eax, [esp + 4 + divisor + 8]
    and eax, 0x7fff
    jnz short .plain
    extended_precision
    mov eax, [esp + 4 + dividend + 8]
    and eax, 0x7fff
    jz short .zero_exponent
    cmp eax, 0x7fff
    je short .restore
    mov eax, [esp + 4 + dividend + 4]
    add eax, eax
    jnc short .restore
    jmp short .normalize
.zero_exponent:
    mov eax, [esp + 4 + dividend + 4]
    add eax, eax
    jc short .restore
.normalize:
    ; Probe a normalized copy. Keep the original divisor on the x87 stack.
    fxch st1
    fstp st0
    fld st0
    fmul dword [normalize]
    fstp tword [esp + 4 + divisor]
    fld tword [esp + 4 + dividend]
    fxch st1
    fwait
    fldcw [esp + saved_cw]
    jmp near .check
.restore:
    fldcw [esp + saved_cw]
    fdivp st1, st0
    ret

__fdiv_fpr:
    sub esp, frame_size
    jmp [dispatch + eax*4]

%macro finish 0
    add esp, frame_size
    ret
%endmacro

%macro invalid_form 0
    add esp, frame_size
    int 6
%endmacro

; With ST(0) as both operands there is no need to rescale.
div_top_0:
    fdiv st0
    finish
invalid_a_0:
    invalid_form
reverse_top_0:
    fdivr st0
    finish
invalid_b_0:
    invalid_form
div_reg_0:
    fdiv st0
    finish
div_pop_0:
    fdivp st0, st0
    finish
reverse_reg_0:
    fdivr st0
    finish
reverse_pop_0:
    fdivrp st0, st0
    finish

; After removing ST(0), the other operand is one register nearer the
; top. ST(1) is already exposed and needs no intermediate exchange.
%macro exchange 1
%if %1 > 1
    %assign depth %1-1
    fxch st%+depth
%endif
%endmacro

%macro register_forms 1
div_top_%1:
    fstp tword [esp + dividend]
    exchange %1
    fld st0
    fstp tword [esp + divisor]
    fstp tword [esp + saved_reg]
    call fdiv_main_routine
    exchange %1
    fld tword [esp + saved_reg]
    fxch st%1
    finish
invalid_a_%1:
    invalid_form
reverse_top_%1:
    fstp tword [esp + divisor]
    exchange %1
    fstp tword [esp + dividend]
    call fdiv_main_routine
    exchange %1
    fld tword [esp + dividend]
    fxch st%1
    finish
invalid_b_%1:
    invalid_form
div_reg_%1:
    fxch st%1
    fstp tword [esp + dividend]
    exchange %1
    fld st0
    fstp tword [esp + divisor]
    fstp tword [esp + saved_reg]
    call fdiv_main_routine
    exchange %1
    fld tword [esp + saved_reg]
    finish
div_pop_%1:
    fstp tword [esp + divisor]
    exchange %1
    fstp tword [esp + dividend]
    call fdiv_main_routine
    exchange %1
    finish
reverse_reg_%1:
    fstp tword [esp + dividend]
    exchange %1
    fstp tword [esp + divisor]
    call fdiv_main_routine
    exchange %1
    fld tword [esp + dividend]
    finish
reverse_pop_%1:
    fstp tword [esp + dividend]
    exchange %1
    fstp tword [esp + divisor]
    call fdiv_main_routine
    exchange %1
    finish
%endmacro

%assign i 1
%rep 7
    register_forms i
%assign i i+1
%endrep

%macro divide_pair 2
    sub esp, frame_size
    fstp tword [esp + %1]
    fstp tword [esp + %2]
    call fdiv_main_routine
    finish
%endmacro

__fdivp_sti_st:
    divide_pair divisor, dividend
__fdivrp_sti_st:
    divide_pair dividend, divisor
__fdiv_chk:
    divide_pair dividend, divisor

; The memory forms take a single or double by value, preserving EAX.
; Test the exponent before loading. For TOP zero, temporarily save
; the next register to make room for the memory operand.
%macro memory_form 6
%1:
    push eax
    mov eax, [esp + 4 + %2]
    and eax, %4
    cmp eax, %4
    je short %%special
    fnstsw ax
    and eax, 0x3800
    jz short %%spill
    fld %3 [esp + 8]
    call %5
    pop eax
    ret %2
%%spill:
    fxch st1
    sub esp, 12
    fstp tword [esp]
    fld %3 [esp + 20]
    call %5
    fld tword [esp]
    fxch st1
    add esp, 12
    pop eax
    ret %2
%%special:
    %6 %3 [esp + 8]
    pop eax
    ret %2
%endmacro

memory_form __fdiv_m32,  4, dword, 0x7f800000, __fdivp_sti_st,  fdiv
memory_form __fdiv_m64,  8, qword, 0x7ff00000, __fdivp_sti_st,  fdiv
memory_form __fdiv_m32r, 4, dword, 0x7f800000, __fdivrp_sti_st, fdivr
memory_form __fdiv_m64r, 8, qword, 0x7ff00000, __fdivrp_sti_st, fdivr
