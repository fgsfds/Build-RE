; TASM 3.1 uses the register-destination encoding throughout GRMATH.
.386P
GRAPH_TEXT SEGMENT BYTE PUBLIC USE32 'CODE'
    ASSUME CS:GRAPH_TEXT
    EXTRN _GRF4UnderFlow:NEAR, _GRF4OverFlow:NEAR, _GRF4DivZero:NEAR
    PUBLIC _GR__FSS, _GR__FSA, _GR__FSM, _GR__FSD

rr macro op, dst, src
    op dst, src
endm

; TASM shortens even NEAR PTR here. Keep the six-byte JNZ and the
; five-byte accumulator form of ADC EAX,0 used by the original object.
jnz32 macro target
    db 0fh, 85h
    dd target - ($ + 4)
endm

adc_zero32 macro
    db 15h
    dd 0
endm

    include grmath.inc
GRAPH_TEXT ENDS
END
