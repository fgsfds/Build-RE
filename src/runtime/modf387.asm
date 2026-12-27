; Return the fractional part in ST(0) and store the chopped integer.
bits 32
extern __CHP
required __8087
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global modf_
segment _TEXT

%define ptr
%define st(x) st %+ x
%include "modf387.inc"
