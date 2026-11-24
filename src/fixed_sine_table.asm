; 2,048 signed 16.16 sine samples, generated without historical inputs.
bits 32
org CODE_ORG
_MySinTable:
%include "fixed_sine.generated.inc"
