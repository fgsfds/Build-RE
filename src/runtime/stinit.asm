; Initialize the standard streams and flush open files on termination.
required __InitFiles_, __full_io_exit_
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
segment _BSS  public use32 class=BSS align=4
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _BSS _DATA

segment _BSS
global ___OpenStreams
___OpenStreams: resd 1

segment XI
    db 0, 32
    dd __InitFiles_

segment YI
    db 0, 32
    dd __full_io_exit_
