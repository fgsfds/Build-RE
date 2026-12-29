; NASM normally selects the opposite direction on a register pair.
; Match the reg,r/m encodings of the original GRAPH bodies.
; Bits 0..2 are the ModR/M index. Bit 3 sets W. Bit 4 requests 66h.
%define op_add 02h
%define op_or  0ah
%define op_adc 12h
%define op_and 22h
%define op_sub 2ah
%define op_xor 32h
%define op_cmp 3ah
%define op_mov 8ah

%define reg_al  0
%define reg_cl  1
%define reg_dl  2
%define reg_bl  3
%define reg_ah  4
%define reg_ch  5
%define reg_dh  6
%define reg_bh  7
%define reg_eax 8
%define reg_ecx 9
%define reg_edx 10
%define reg_ebx 11
%define reg_ebp 13
%define reg_esi 14
%define reg_ax  24
%define reg_cx  25
%define reg_dx  26
%define reg_bx  27
%define reg_si  30
%define reg_di  31

%macro rr 3
    %assign %%dst reg_ %+ %2
    %assign %%src reg_ %+ %3
    %if (%%dst ^ %%src) & 24
        %error Mixed register sizes
    %endif
    %if %%dst & 16
        db 66h
    %endif
    db op_ %+ %1 + ((%%dst >> 3) & 1), 0c0h | ((%%dst & 7) << 3) | (%%src & 7)
%endmacro

; NASM normally writes SS before 66h. The original tests use 66h first.
%macro test_word 1
    db 66h
    cmp dword ss:[%1], 0
%endmacro
