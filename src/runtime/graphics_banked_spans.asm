; Flat control for banked byte operations.
BITS 32
ORG 0x72b82

_Zap19_ equ 0x7279a
_Fill19_ equ 0x727b8
_PixCopy19_ equ 0x727fa
_PixRead19_ equ 0x72828
__VGAPage equ 0x289249
__SetVGAPage equ 0x2891e8

%include "src/runtime/rr.inc"
%include "src/runtime/svgadraw.inc"
