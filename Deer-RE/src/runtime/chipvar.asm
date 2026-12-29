; The startup check and the guarded division routines share this flag.
required verify_pentium_fdiv_bug_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global ___chipbug, __chipbug

segment _DATA
___chipbug:
__chipbug: dd 0
