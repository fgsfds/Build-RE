# Named Build engine scalar state, reconstructed from original debug names and consumers.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if ENGINE_SCALAR_FIELD == 0
_moustat:
    .byte 0
.elseif ENGINE_SCALAR_FIELD == 1
_chainnumpages:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 2
_stereofps:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 3
_curbrightness:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 4
_pic:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 5
_artsize:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 6
_cachesize:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 7
_xdimen:
    .long -1
.elseif ENGINE_SCALAR_FIELD == 8
_screen:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 9
_tablesloaded:
    .byte 0
.elseif ENGINE_SCALAR_FIELD == 10
_qsetmode:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 11
_transluc:
    .long 0
.elseif ENGINE_SCALAR_FIELD == 12
_translucloaded:
    .byte 0
.elseif ENGINE_SCALAR_FIELD == 13
_capturecount:
    .word 0
.elseif ENGINE_SCALAR_FIELD == 14
_editstatus:
    .word 0
.elseif ENGINE_SCALAR_FIELD == 15
_artfil:
    .long -1
.elseif ENGINE_SCALAR_FIELD == 16
_setviewcnt:
    .long 0
.else
    .error "invalid engine scalar field"
.endif
ps_module_end:
