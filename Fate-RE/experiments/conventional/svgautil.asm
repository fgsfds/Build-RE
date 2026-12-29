; SVGA page selection, movement and banked operations.
BITS 32
segment _DATA public align=2 use32 class=DATA
group DGROUP _DATA
segment GRAPH_TEXT public align=1 use32 class=CODE

extern __VGAPage:wrt DGROUP, __VGAGran:wrt DGROUP, __SetVGAPage:wrt DGROUP
extern _Zap19_, _Fill19_, _PixCopy19_, _PixRead19_

global _PageVESA_, _PageVideo7_, _PageCirrus_
global _PageParadise_, _PageATI_, _PageTseng3_
global _PageTseng4_, _PageOak_, _PageTrident_
global _PageChips_, _PageGenoa_, _PageS3_
global _MoveUp100_, _MoveDown100_, _MoveUp128_
global _MoveDown128_, _MoveLeft256_, _MoveRight256_
global _MoveUp640_, _MoveDown640_, _MoveUp800_
global _MoveDown800_, _MoveUp1024_, _MoveDown1024_
global _Zap256_, _Fill256_, _PixCopy256_
global _PixRead256_, _ScanLeft256_, _ScanRight256_

%include "rr.inc"
%include "vgapage.inc"
%include "svgapage.inc"
%include "svgamove.inc"
%include "svgadraw.inc"
