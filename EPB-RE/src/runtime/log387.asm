; Natural, binary and common logarithms. The IF entries take ST(0).
; The C entries load a stack argument and discard it on return.
bits 32
extern __log87_err_
required __8087
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global log_, log2_, log10_
global IF@LOG, IF@DLOG, IF@LOG2, IF@DLOG2, IF@LOG10, IF@DLOG10
segment _TEXT

; Keep the three public C aliases before the Fortran entries in PUBDEF.
log_ equ natural
log2_ equ binary
log10_ equ common_log
%define log_ natural
%define log2_ binary
%define log10_ common_log
%define ptr
%define st(x) st %+ x
%include "log387.inc"
