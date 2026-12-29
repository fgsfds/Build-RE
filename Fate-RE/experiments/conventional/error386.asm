; Adapted from Deer-RE b587a78. See the startup library notes.
.386p
name error386
_TEXT segment word public use32 'CODE'
extrn __set_errno_dos_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __doserror_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
__doserror_:
    jnc dos_success
    and eax, 0ffffh
    push eax
    call __set_errno_dos_
    pop eax
    jmp short dos_done
dos_success:
    sub eax, eax
dos_done:
    ret
_TEXT ends
end
