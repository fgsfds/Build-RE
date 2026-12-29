; Hercules interleaves four 8 KiB banks. Change only DI, including
; the wrap test. The copied fragments end immediately before RET.
herc_row equ 90

    db _HercMoveUp_.fragment_end - _HercMoveUp_
_HercMoveUp_:
    add di, 6000h
    jns short .finish
    sub di, 8000h - herc_row
.finish:
    sub di, herc_row
.fragment_end:
    ret

    db _HercMoveDown_.fragment_end - _HercMoveDown_
_HercMoveDown_:
    sub di, 6000h
    jns short .finish
    add di, 8000h - herc_row
.finish:
    add di, herc_row
.fragment_end:
    ret
