; The update omits the stack check. Keep the assembly oracle shared.
%if PATCHED != 1
    %error Expected the November update
%endif
%include "dispatch_fli_chunks.asm"
