; Flat control for bank-specific selectors and movement fragments.
BITS 32
ORG 0x72936

__VGAGran equ 0x289248
__VGAPage equ 0x289249
__SetVGAPage equ 0x2891e8

%include "src/runtime/rr.inc"
%include "src/runtime/svgapage.inc"
%include "src/runtime/svgamove.inc"
