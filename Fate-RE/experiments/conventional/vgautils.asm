; Byte-pixel VGA callbacks and CS-relative plot dispatch.
BITS 32
segment _DATA public align=2 use32 class=DATA
group DGROUP _DATA
segment GRAPH_TEXT public align=1 use32 class=CODE

extern __PlotAct:wrt DGROUP, __Transparent:wrt DGROUP
extern _CoXor_, _CoOr_

global _And19_, _Rep19_, _MoveUp19_
global _MoveDown19_, _MoveLeft19_, _MoveRight19_
global _GetDot19_, _Zap19_, _Fill19_
global _PixCopy19_, _PixRead19_, _ScanLeft19_
global _ScanRight19_

%include "rr.inc"
%include "vgapix.inc"
