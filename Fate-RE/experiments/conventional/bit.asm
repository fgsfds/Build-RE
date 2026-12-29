; Assembly sides of the byte operations supplied by gfxbits.c.
.386P
_DATA SEGMENT WORD PUBLIC USE32 'DATA'
_DATA ENDS
DGROUP GROUP _DATA
BITOPS_TEXT SEGMENT BYTE PUBLIC USE32 'CODE'
    ASSUME CS:BITOPS_TEXT, SS:DGROUP
rr macro op, dst, src
    op dst, src
endm
    PUBLIC replace_masked_byte_, replace_byte_run_, and_masked_byte_
    include bitops.inc
BITOPS_TEXT ENDS
_DATA SEGMENT WORD PUBLIC USE32 'DATA'
    PUBLIC _masked_byte_op, _byte_run_op
_masked_byte_op DD OFFSET replace_masked_byte_
_byte_run_op DD OFFSET replace_byte_run_
_DATA ENDS
BITCOPY_TEXT SEGMENT BYTE PUBLIC USE32 'CODE'
    ASSUME CS:BITCOPY_TEXT, SS:DGROUP
    EXTRN _bitmap_edge_masks:BYTE
; Row zero and the trailing lookup share their last and first byte.
trailing_masks equ _bitmap_edge_masks + 7
    PUBLIC BitCopy
    include bitblit.inc
BITCOPY_TEXT ENDS
END
