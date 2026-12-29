modf_:
    push eax
    fld qword ptr [esp + 8]
    fld st(0)
    call __CHP
    fsub st(1), st(0)
    mov eax, [esp + 16]
    fstp qword ptr [eax]
    pop eax
    fwait
    ret 12
