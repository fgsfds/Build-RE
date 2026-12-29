.386p
name memalloc
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __MemAllocator, __MemFree
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
exchange_neighbors macro
    xchg edx,edi
endm
include memalloc.inc
_TEXT ends
end
