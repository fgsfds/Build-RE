; Watcom-style x87 truncation. Leave the caller's control word intact.
BITS 32
ORG 0x60304

%define ptr
%include "src/runtime/fchop.inc"
