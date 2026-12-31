; Build a child environment and command tail, then invoke DOS EXEC.
BITS 32
ORG 0x67603

_dosretax_ equ 0x65718
exec_environment equ 0x173e0
exec_environment_selector equ 0x173e4
exec_command_tail equ 0x173e6
exec_command_selector equ 0x173ea
exec_fcb1_offset equ 0x173ec
exec_fcb1_selector equ 0x173f0
exec_fcb2_offset equ 0x173f2
exec_fcb2_selector equ 0x173f6
exec_reserved_1 equ 0x173f8
exec_reserved_2 equ 0x173fc
saved_stack_pointer equ 0x17400
saved_stack_selector equ 0x17404
saved_data_selector equ 0x17406
__child equ 0x14494

    times 312 db 0    ; The environment builder is supplied by C.

    times 85 db 0    ; build_command_tail is supplied by C.

; NASM omits the segment move prefix that WASM emits for word variables.
%define seg_word db 066h
%define ptr
%define offset
%include "src/runtime/execbody.inc"
