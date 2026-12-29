; An individual WLIB member supplies one public state byte and one
; initialization record. The state byte is also the extraction symbol.
; The empty public segments mark the ends of the combined table.
bits 32
%macro gf1_entry 3
    ; Declare before _DATA so NASM uses the target frame, as in the library.
    extern  %3
    segment _DATA public use32 class=DATA align=2
    global  %1
%1: db      0

    segment _GF1INITS public use32 class=DATA align=2
    segment _GF1INIT public use32 class=DATA align=2
    db      0, %2
    dd      %3
    segment _GF1INITE public use32 class=DATA align=2
    group   DGROUP _GF1INITE _GF1INIT _GF1INITS _DATA
%endmacro
