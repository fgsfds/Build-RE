; Flat control for the two assembly contributions to the bitmap driver.
BITS 32
ORG 0x63b48

_masked_byte_op equ 0x199ac
_byte_run_op    equ 0x199b0

%define ptr
%include "src/runtime/rr.inc"

_bitmap_edge_masks:
trailing_masks equ _bitmap_edge_masks + 7
    times 24 db 0 ; graphics_bitmap_masks.c

%include "src/runtime/bitops.inc"

; The 152-byte selector and combine object goes between these portions
; in the linked image. It occupies no space in this flat control.
%include "src/runtime/bitblit.inc"
