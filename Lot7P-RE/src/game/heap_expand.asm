bits 32

; The default out-of-memory hook declines a retry.
heap_expand:
    xor eax, eax
    ret
