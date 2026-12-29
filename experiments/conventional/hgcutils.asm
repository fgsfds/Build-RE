; Hercules cursor fragments.
BITS 32
segment GRAPH_TEXT public align=1 use32 class=CODE

global _HercMoveUp_, _HercMoveDown_

%include "hgcmove.inc"
