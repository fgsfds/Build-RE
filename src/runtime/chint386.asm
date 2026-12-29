; Restore the saved interrupt frame and transfer to the previous handler at DX:EAX.
bits 32

segment _TEXT public use32 class=CODE align=2
global _chain_intr_

%include "chint386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
