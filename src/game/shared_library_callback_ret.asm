bits 32

; Default floating exception callback. The retail linker places this
; after the main wrapper, the patched linker after the callback forwarding jump.
shared_library_callback_ret:
    ret
