; The update omits the stack check. Keep the assembly oracle shared.
%if PATCHED != 1
    %error Expected the November update
%endif
%include "decode_fli_byte_runs.asm"
