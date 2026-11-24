# Restored from original torch concatenation and CD marker copy paths.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if TORCH_CD_TEXT_FIELD == 0
torch_message_prefix:
    .asciz "Torch is "
.elseif TORCH_CD_TEXT_FIELD == 1
torch_lit_retail:
    .asciz "LIT"
.elseif TORCH_CD_TEXT_FIELD == 2
torch_out_retail:
    .asciz "OUT"
.elseif TORCH_CD_TEXT_FIELD == 3
torch_lit_september:
    .asciz "lit"
.elseif TORCH_CD_TEXT_FIELD == 4
torch_out_september:
    .asciz "out"
.elseif TORCH_CD_TEXT_FIELD == 5
cd_marker_path:
    .asciz "X:pwrslave.lid"
.else
    .error "Unknown torch or CD text field"
.endif
ps_module_end:
