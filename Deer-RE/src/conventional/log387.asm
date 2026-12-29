.386p
.387
name log387
_TEXT segment word public use32 'CODE'
extrn __log87_err_:near
_TEXT ends
_DATA segment word public use32 'DATA'
extrn __8087:byte
_DATA ends
DGROUP group _DATA

public log_, log2_, log10_
public IF@LOG, IF@DLOG, IF@LOG2, IF@DLOG2, IF@LOG10, IF@DLOG10
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include log387.inc
_TEXT ends
end
