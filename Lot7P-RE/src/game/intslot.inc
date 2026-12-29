; Both interrupt callers enter at table + three times the vector.
interrupt_stubs:
    int 0
    ret
    int 1
    ret
    int 2
    ret
interrupt_breakpoint:
    db 0cch ; int3
    nop
    ret
    vector_four 4
    vector_four 8
    vector_four 12
    vector_row 16
    vector_row 32
    vector_row 48
    vector_row 64
    vector_row 80
    vector_row 96
    vector_row 112
    vector_row 128
    vector_row 144
    vector_row 160
    vector_row 176
    vector_row 192
    vector_row 208
    vector_row 224
    vector_row 240
