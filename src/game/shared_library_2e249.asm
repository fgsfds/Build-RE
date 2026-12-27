bits 32

; Dispatch through the floating output slot, which is initialized by the runtime.
shared_library_2e249:
.branch_0:
    call dword [FLOAT_OUTPUT_CALLBACK]
    ret
