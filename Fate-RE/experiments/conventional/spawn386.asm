.386p
name spawn386

_TEXT segment byte public use32 'CODE'
extrn _dosretax_:near
_TEXT ends
; The loader clears this private block. DOS far addresses take six bytes.
_DATA segment word public use32 'DATA'
; Retain both unused imports in their original EXTDEF order.
extrn _errno:dword, __child:dword, __osmajor:byte
exec_environment dd ?
exec_environment_selector dw ?
exec_command_tail dd ?
exec_command_selector dw ?
exec_fcb1_offset dd ?
exec_fcb1_selector dw ?
exec_fcb2_offset dd ?
exec_fcb2_selector dw ?
exec_reserved_1 dd ?
exec_reserved_2 dd ?
saved_stack_pointer dd ?
saved_stack_selector dw ?
saved_data_selector dw ?
_DATA ends
DGROUP group _DATA

public __dospawn
assume cs:_TEXT, ds:DGROUP
_TEXT segment byte public use32 'CODE'
; Word declarations already give each segment move its 66h prefix.
seg_word macro
endm
include execbody.inc
_TEXT ends
end
