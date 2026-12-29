; Flat control for the two GRAPH members. The conventional build gives
; each its own relocatable segment and resolves the three exits in WLINK.
BITS 32
ORG 0x73cca

_GRF4UnderFlow equ 0x73fda
_GRF4OverFlow  equ 0x73fdd
_GRF4DivZero   equ _GRF4OverFlow

%include "src/runtime/fdfs386.inc"

%include "src/runtime/rr.inc"

%macro jnz32 1
    jnz near %1
%endmacro

%macro adc_zero32 0
    adc eax, strict dword 0
%endmacro

%include "src/runtime/grmath.inc"
