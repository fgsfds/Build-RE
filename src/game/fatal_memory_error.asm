bits 32

; The legacy filename and MEMORY_ERROR_MESSAGE define refer to the initial
; floating I/O fallback. Both slots report missing floating-point support.
fatal_memory_error:
    push edx
    mov eax, MEMORY_ERROR_MESSAGE
    mov edx, 1
    jmp near FUNCTION_25817
