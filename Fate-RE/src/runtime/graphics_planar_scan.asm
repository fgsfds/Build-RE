; Scan planar graphics pixels using the VGA color compare registers.
BITS 32
ORG 0x725f7

%include "src/runtime/rr.inc"
%include "src/runtime/egascan.inc"
