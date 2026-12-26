; One Watcom unit. The private save and restore callbacks precede its three publics.
%include "save_fpu_context.asm"
%include "restore_fpu_context.asm"
%include "bind_fpu_runtime.asm"
%include "fpu_runtime_callback.asm"
%include "detect_fpu_runtime.asm"
