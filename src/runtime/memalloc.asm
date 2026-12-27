bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __MemAllocator, __MemFree
segment _TEXT

%define ptr
; NASM and WASM encode the register fields of XCHG in opposite order.
%define exchange_neighbors xchg edi,edx
%include "memalloc.inc"
