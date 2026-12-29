; Shared with EPB-RE 8ecc9114, based on Deer-RE 74c20855.
; Watcom 10.5 checked FDIV. The NASM wrapper in src/runtime shares
; the adjustment algorithm and register templates with this module.
; WASM emits the original three private procedure records.
.386p
.387
name chipd32
_TEXT segment dword public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
; DGROUP precedes DATA32 in LNAMES. WASM reverses the segment list.
DGROUP group _DATA, CONST32, BSS32, DATA32
DATA32 segment dword public use32 'DATA'
DATA32 ends
CONST32 segment dword public use32 'CONST'
CONST32 ends
BSS32 segment dword public use32 'BSS'
BSS32 ends

public __fdiv_fpr, __fdiv_chk, __fdiv_m32, __fdiv_m64, __fdiv_m32r, __fdiv_m64r
assume cs:_TEXT, ds:DGROUP
DATA32 segment dword public use32 'DATA'
; Index with the four bits following the explicit integer bit.
bad_divisors  db 0,1,0,0, 4,0,0,7, 0,0,10,0, 0,13,0,0
scale_down    dd 0.9375
scale_up      dd 1.0625
normalize     dd 5f000000h             ; 2^63

; Eight encodings per ST(i), including the two invalid forms.
dispatch label dword
row macro idx
    dd div_top_&idx, invalid_a_&idx, reverse_top_&idx, invalid_b_&idx
    dd div_reg_&idx, div_pop_&idx, reverse_reg_&idx, reverse_pop_&idx
endm
    row 0
    row 1
    row 2
    row 3
    row 4
    row 5
    row 6
    row 7

DATA32 ends
_TEXT segment dword public use32 'CODE'
; Each extended operand occupies a 12-byte slot. The CALL to the
; common routine pushes another four bytes below this frame.
frame_size equ 44
divisor    equ 0
dividend   equ 12
saved_reg  equ 32
saved_cw   equ 28                       ; offsets inside fdiv_main_routine
working_cw equ 32

extended_precision macro
    fnstcw word ptr [esp + saved_cw]
    mov eax, [esp + saved_cw]
    or eax, 033fh                     ; mask exceptions, extended precision
    and eax, 0f3ffh                    ; round to nearest
    mov [esp + working_cw], eax
    fldcw word ptr [esp + working_cw]
endm

scaled_divide macro factor
    fmul dword ptr [factor]
    fxch st(1)
    fmul dword ptr [factor]
    fxch st(1)
    fldcw word ptr [esp + saved_cw]
    fdivp st(1), st
    ret
endm

fdiv_main_routine proc near private
include divmain.inc
fdiv_main_routine endp

__fdiv_fpr:
    sub esp, frame_size
    jmp dword ptr [dispatch + eax*4]

finish macro
    add esp, frame_size
    ret
endm

invalid_form macro
    add esp, frame_size
    int 6
endm

; With ST(0) as both operands there is no need to rescale.
div_top_0:
    fdiv st, st(0)
    finish
invalid_a_0:
    invalid_form
reverse_top_0:
    fdivr st, st(0)
    finish
invalid_b_0:
    invalid_form
div_reg_0:
    fdiv st, st(0)
    finish
div_pop_0:
    fdivp st(0), st
    finish
reverse_reg_0:
    fdivr st, st(0)
    finish
reverse_pop_0:
    fdivrp st(0), st
    finish

; After removing ST(0), the other operand is one register nearer the
; top. ST(1) is already exposed and needs no intermediate exchange.
exchange macro idx
if idx gt 1
    fxch st(idx-1)
endif
endm

reg_label macro stem, which
stem&_&which:
endm

form_label macro stem
    reg_label stem, %reg_index
endm

register_forms macro idx
    reg_index = idx
    include divreg.inc
endm

    register_forms 1
    register_forms 2
    register_forms 3
    register_forms 4
    register_forms 5
    register_forms 6
    register_forms 7

divide_pair macro firstOp, secondOp
    sub esp, frame_size
    fstp tbyte ptr [esp + firstOp]
    fstp tbyte ptr [esp + secondOp]
    call fdiv_main_routine
    finish
endm

__fdivp_sti_st proc near private
    divide_pair divisor, dividend
__fdivp_sti_st endp

__fdivrp_sti_st proc near private
    divide_pair dividend, divisor
__fdivrp_sti_st endp

__fdiv_chk:
    divide_pair dividend, divisor

; The memory forms take a single or double by value, preserving EAX.
; Test the exponent before loading. For TOP zero, temporarily save
; the next register to make room for the memory operand.
memory_form macro entryName, numBytes, opType, exponent, callTarget, opCode
    local spill, special
entryName:
    push eax
    mov eax, [esp + 4 + numBytes]
    and eax, exponent
    cmp eax, exponent
    je short special
    fnstsw ax
    and eax, 3800h
    jz short spill
    fld opType ptr [esp + 8]
    call callTarget
    pop eax
    ret numBytes
spill:
    fxch st(1)
    sub esp, 12
    fstp tbyte ptr [esp]
    fld opType ptr [esp + 20]
    call callTarget
    fld tbyte ptr [esp]
    fxch st(1)
    add esp, 12
    pop eax
    ret numBytes
special:
    opCode opType ptr [esp + 8]
    pop eax
    ret numBytes
endm

memory_form __fdiv_m32,  4, dword, 7f800000h, __fdivp_sti_st,  fdiv
memory_form __fdiv_m64,  8, qword, 7ff00000h, __fdivp_sti_st,  fdiv
memory_form __fdiv_m32r, 4, dword, 7f800000h, __fdivrp_sti_st, fdivr
memory_form __fdiv_m64r, 8, qword, 7ff00000h, __fdivrp_sti_st, fdivr
_TEXT ends
end
