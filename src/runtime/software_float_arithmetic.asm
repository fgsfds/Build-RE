; Flat control for the two GRAPH members. The conventional build gives
; each its own relocatable segment and resolves the three exits in WLINK.
BITS 32
ORG 0x73cca

_GRF4UnderFlow equ 0x73fda
_GRF4OverFlow  equ 0x73fdd
_GRF4DivZero   equ _GRF4OverFlow

%include "src/runtime/fdfs386.inc"

; TASM uses the register-destination form for register pairs. NASM
; defaults to the opposite direction. Keep this adapter local to the
; flat build so the shared instructions can name both registers.
%define op_add 02h
%define op_or  0ah
%define op_adc 12h
%define op_sub 2ah
%define op_mov 8ah
%define reg_al  0
%define reg_cl  1
%define reg_dl  2
%define reg_bl  3
%define reg_ch  5
%define reg_bh  7
; Bit 3 marks a dword register.
%define reg_eax 8
%define reg_ecx 9
%define reg_edx 10

%macro rr 3
    %assign %%dst reg_ %+ %2
    %assign %%src reg_ %+ %3
    %if (%%dst ^ %%src) & 8
        %error Mixed register sizes
    %endif
    db op_ %+ %1 + (%%dst >> 3), 0c0h | ((%%dst & 7) << 3) | (%%src & 7)
%endmacro

%macro jnz32 1
    jnz near %1
%endmacro

%macro adc_zero32 0
    adc eax, strict dword 0
%endmacro

%include "src/runtime/grmath.inc"
