# Reconstructed xmsg module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__exit_with_msg_:
    {disp32} jmp __do_exit_with_msg__
__fatal_runtime_error_:
    push ebx
    push ecx
    mov ebx, eax
    mov ecx, edx
    mov edx, ds
    call __EnterWVIDEO_
    test eax, eax
    jne xmsg_at_001f
    mov eax, ebx
    mov edx, ecx
    call __do_exit_with_msg__
xmsg_at_001f:
    pop ecx
    pop ebx
    ret
ps_module_end:
