; Shared packed-pixel driver with native segment and external fixups.
.386P
_DATA SEGMENT WORD PUBLIC USE32 'DATA'
_DATA ENDS
DGROUP GROUP _DATA
GRAPH_TEXT SEGMENT BYTE PUBLIC USE32 'CODE'
    ASSUME CS:GRAPH_TEXT, SS:DGROUP
rr macro op, dst, src
    op dst, src
endm
; Declare the blitter first. Its provider also initializes both SS
; callbacks. Library extraction order affects native LE record order.
    EXTRN BitCopy:NEAR, BitReplace:NEAR, BitXor:NEAR, BitAnd:NEAR, BitOr:NEAR
    EXTRN __PlotAct:WORD, __Transparent:WORD

test_word macro location
    cmp word ptr ss:[location], 0
endm

xlat_cs macro
    xlat cs:[ebx]
endm

; TASM shortens even NEAR PTR on the shared span entry.
jmp32 macro target
    db 0e9h
    dd target - ($ + 4)
endm

    PUBLIC _CoXor_
    PUBLIC _CoAnd_
    PUBLIC _CoRep_
    PUBLIC _CoOr_
    PUBLIC _Move2Right_
    PUBLIC _Move1Right_
    PUBLIC _Move2Left_
    PUBLIC _Move1Left_
    PUBLIC _MoveUp_
    PUBLIC _MoveDown_
    PUBLIC _Get1Dot_
    PUBLIC _Get2Dot_
    PUBLIC _Pix2Copy_
    PUBLIC _Pix1Copy_
    PUBLIC _Pix2Read_
    PUBLIC _Pix1Read_
    PUBLIC _Pix1Zap_
    PUBLIC _Pix1Fill_
    PUBLIC _Pix2Zap_
    PUBLIC _Pix2Fill_
    PUBLIC _CGAScanLeft_
    PUBLIC _CGAScan1Right_
    PUBLIC _CGAScan2Right_

    include cgapix.inc
    include cgaspans.inc
GRAPH_TEXT ENDS
END
