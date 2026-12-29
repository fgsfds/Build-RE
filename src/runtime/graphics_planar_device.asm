; BIOS mode selection and planar graphics device fragments.
BITS 32
ORG 0x72136

    times 193 db 0 ; BIOS mode support and setting are supplied by matching C

%include "src/runtime/hgcmove.inc"

%include "src/runtime/rr.inc"
%include "src/runtime/egapix.inc"
