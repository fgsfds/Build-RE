# One-byte cache lock state, passed by address to allocache_.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if ENGINE_CACHE_LOCK_FIELD == 0
_zerochar:
    .byte 0
.elseif ENGINE_CACHE_LOCK_FIELD == 1
_onechar:
    .byte 1
.else
    .error "invalid engine cache lock field"
.endif
ps_module_end:
