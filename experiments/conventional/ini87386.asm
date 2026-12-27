; Adapted from Deer-RE d3b24b83. See the shared x87 instructions.
; Distinguish 287 and 387 infinity behavior, then install the caller's control word.
bits 32
segment _TEXT public use32 class=CODE align=2
global __init_80x87

%define st(x) st %+ x
%include "ini87386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
