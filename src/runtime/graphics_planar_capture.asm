; Capture planar bitmap data and draw solid or patterned VGA spans.
BITS 32
ORG 0x72422

two_plane_color_map equ 0x6221b
__Transparent equ 0x16c95
__PlotAct equ 0x16c9f

%include "src/runtime/rr.inc"
%include "src/runtime/egaread.inc"
