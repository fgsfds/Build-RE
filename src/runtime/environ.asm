; The environment vector and ownership mask start empty.
required __setenvp_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA

segment _DATA
global _environ, ___env_mask
_environ: dd 0
___env_mask: dd 0

segment XI
    db 0, 32
    dd __setenvp_
