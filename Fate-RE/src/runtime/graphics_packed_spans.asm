; Flat control for the span writers and scan callbacks.
BITS 32
ORG 0x61ebb

pixel_action_table equ 0x61eab
__Transparent equ 0x16c95
__PlotAct     equ 0x16c9f

%define ptr
%define offset
%include "src/runtime/rr.inc"

%macro xlat_cs 0
    cs xlatb
%endmacro

%macro jmp32 1
    jmp near %1
%endmacro

%include "src/runtime/cgaspans.inc"
