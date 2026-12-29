; Planar EGA pixel, span, copy and scan operations.
BITS 32
segment _DATA public align=2 use32 class=DATA
group DGROUP _DATA
segment GRAPH_TEXT public align=1 use32 class=CODE

extern __PlotAct:wrt DGROUP, __Transparent:wrt DGROUP

global _EGAMoveUpHi_, _EGAMoveDownHi_, _EGAMoveUpLo_
global _EGAMoveDownLo_, _EGAMoveLeft_, _EGAMoveRight_
global _EGARep_, _EGAGetDotMono_, _EGAGetDotEO_
global _EGAGetDot_, _EGAPixCopyEO_, _EGAPixCopyMono_
global _EGAPixCopy_, _EGAReadRowEO_, _EGAReadRowMono_
global _EGAReadRow_, _EGAZapMono_, _EGAZapEO_
global _EGAZap_, _EGAFillMono_, _EGAFillEO_
global _EGAFill_, _EGAScanLeftEO_, _EGAScanLeftMono_
global _EGAScanLeft_, _EGAScanRightEO_, _EGAScanRightMono_
global _EGAScanRight_

%include "rr.inc"
%include "egapix.inc"
%include "egawrite.inc"
%include "egaread.inc"
%include "egascan.inc"
