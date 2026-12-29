; Assemble the conversion member with WASM's register encodings.
.386P
name fdfs386
GRAPH_TEXT SEGMENT WORD PUBLIC USE32 'CODE'
    ASSUME CS:GRAPH_TEXT
    PUBLIC _GR__FDFS
    include fdfs386.inc
GRAPH_TEXT ENDS
END
