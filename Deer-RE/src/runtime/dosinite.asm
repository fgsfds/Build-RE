; Adapted from Fate-RE 013e1470, src/runtime/fpu_startup.asm.
; Initialize the x87 and install or restore the extender-specific handler.
BITS 32
; Declare external code before selecting a segment so NASM uses the
; target frame for both near calls and interrupt handler addresses.
extern __int7, __int7_pl3, __hook387, __unhook387
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
group DGROUP _DATA

extender_config:        times 64 db 0
saved_vector_offset:    dd 0
saved_vector_selector:  dw 0
saved_msw_bits:         dw 0
fpu_handler_installed:  db 0

extern __8087:wrt DGROUP, __8087cw:wrt DGROUP
extern __Extender:wrt DGROUP, __X32VM:wrt DGROUP
extern __D16Infoseg:wrt DGROUP, __x386_zero_base_selector:wrt DGROUP
extern __GDAptr:wrt DGROUP
global __sys_init_387_emulator, __sys_fini_387_emulator
segment _TEXT

%define ptr
%define load_gate_selector mov cx, cs
%include "dosinite.inc"
