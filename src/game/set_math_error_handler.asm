bits 32

; Replace the runtime math error handler.
set_math_error_handler:
    mov dword [STATE_37D8], eax
    ret
