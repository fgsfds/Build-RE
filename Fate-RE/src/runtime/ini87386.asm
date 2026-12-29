; Adapted from Deer-RE d3b24b83. The flat and OMF forms share all instructions.
; Distinguish 287 and 387 infinity behavior, then install the caller's control word.
bits 32

%define st(x) st %+ x
%include "src/runtime/ini87386.inc"
