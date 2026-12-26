bits 32

; Zero alignment after the delay thunk and, in patched builds, just before it.
runtime_padding_8:
    times 1 db 0
