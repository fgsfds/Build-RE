; Public clock entry and its process start-time initializer.
required __clock_init_, __clock_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA

segment XI
    db 0, 32
    dd __clock_init_

segment _TEXT
global clock_
clock_:
    jmp near __clock_
