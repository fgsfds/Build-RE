; DOS extender selector marker consumed by C startup.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __DOSseg__
__DOSseg__ equ 0x1234
