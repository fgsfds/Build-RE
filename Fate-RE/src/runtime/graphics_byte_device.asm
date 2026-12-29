; Flat controls for byte pixels and the first three bank selectors.
; CS offsets below use the CODE object base.
BITS 32
ORG 0x62764

_CoXor_ equ 0x61dc5
_CoOr_ equ 0x61ddf
__Transparent equ 0x16c95
__PlotAct equ 0x16c9f
__VGAGran equ 0x289248
__VGAPage equ 0x289249

%include "src/runtime/rr.inc"
%include "src/runtime/vgapix.inc"
%include "src/runtime/vgapage.inc"
