bits 32

; Dispatch the installed floating-point exception hook.
invoke_exception_callback:
    call dword [STATE_276C]
    ret
