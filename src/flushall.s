# Reconstructed flushall module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
flushall_:
    {noimm8s} mov eax, 0xffffffff
__flushall_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov edx, dword ptr [___OpenStreams]
    xor ebx, ebx
    jmp flushall_at_002a
flushall_at_0014:
    mov eax, dword ptr [edx + 4]
    test dword ptr [eax + 0xc], ecx
    je flushall_at_0028
    inc ebx
    test byte ptr [eax + 0xd], 0x10
    je flushall_at_0028
    call __flush_
flushall_at_0028:
    mov edx, dword ptr [edx]
flushall_at_002a:
    test edx, edx
    jne flushall_at_0014
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
