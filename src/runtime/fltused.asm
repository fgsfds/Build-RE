; Referencing _fltused_ installs the floating-point format handlers.
required __setEFGfmt_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA

global _fltused_
_fltused_ equ 0

segment XI
    db 0, 32
    dd __setEFGfmt_
