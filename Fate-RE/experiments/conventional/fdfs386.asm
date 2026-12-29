; Assemble the conversion member with WASM's register encodings.
.386P
name fdfs386
MATH_TEXT SEGMENT WORD PUBLIC USE32 'CODE'
    ASSUME CS:MATH_TEXT
    PUBLIC __FDFS
    include fdfs386.inc
MATH_TEXT ENDS
END
