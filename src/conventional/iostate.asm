.386
.model flat

.data
public _lot7p_dos_error_table, _lot7p_file_create_mask, _lot7p_handle_table_count
public _lot7p_handle_flags, _lot7p_standard_streams, _lot7p_stderr_buffer_flags
public _lot7p_standard_streams_end
_lot7p_dos_error_table label byte
include dosmap.inc
_lot7p_file_create_mask dd 0
_lot7p_handle_table_count dd 20
initial_modes macro in_, out_, err_, aux_, prn_
handle_modes label dword
    dd in_, out_, err_, aux_, prn_
    dd 15 dup (0)
_lot7p_handle_flags dd offset handle_modes

_lot7p_standard_streams label byte
    dd 0, 0, 0, in_, 0, 0
    dw 0
    dd 0, 0, 0, out_, 1, 0
    dw 0
    dd 0, 0, 0
    db err_
_lot7p_stderr_buffer_flags db 0
    dw 0
    dd 2, 0
    dw 0
    dd 0, 0, 0, aux_, 3, 0
    dw 0
    dd 0, 0, 0, prn_, 4, 0
    dw 0
endm
include ioslots.inc
    db 390 dup (0)
_lot7p_standard_streams_end db 61h
    db 3 dup (0)

.data?
public _lot7p_dos_error_value
_lot7p_dos_error_value dd ?
end
