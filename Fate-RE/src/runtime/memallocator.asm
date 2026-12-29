BITS 32
%define ptr
; NASM and WASM encode the register fields of XCHG in opposite order.
%define exchange_neighbors xchg edi,edx
%include "src/runtime/memalloc.inc"
