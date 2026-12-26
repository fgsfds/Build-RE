; Return the fractional part in ST(0) and store the chopped integer.
bits 32
extern __CHP
required __8087
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global modf_
segment _TEXT

modf_:
    push eax
    fld qword [esp + 8]
    fld st0
    call __CHP
    fsub st1, st0
    mov eax, [esp + 16]
    fstp qword [eax]
    pop eax
    fwait
    ret 12
