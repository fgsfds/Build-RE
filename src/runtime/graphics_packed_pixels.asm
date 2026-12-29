; Flat control. The driver uses CS-relative code pointers and SS data.
BITS 32
ORG 0x61dc4

__PlotAct  equ 0x16c9f
BitCopy    equ 0x63c2d
BitReplace equ 0x63bd1
BitXor     equ 0x63c16
BitAnd     equ 0x63be8
BitOr      equ 0x63bff

%define ptr
%define offset
%include "src/runtime/rr.inc"
%include "src/runtime/cgapix.inc"
