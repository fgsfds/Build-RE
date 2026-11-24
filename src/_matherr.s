# Reconstructed _matherr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_set_matherr_:
    mov dword ptr [__RWD_matherr], eax
    ret
__rterrmsg_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    {noimm8s} mov eax, 2
    call __get_std_stream_
    mov ebx, eax
    mov eax, esi
    mov edx, ebx
    mov eax, dword ptr [eax*4 + _Msgs]
    call fputs_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25189
    mov edx, ebx
    call fputs_
    mov edx, ebx
    mov eax, ecx
    call fputs_
    {noimm8s} mov eax, 0xa
    mov edx, ebx
    call fputc_
    pop esi
    pop ecx
    pop ebx
    ret
_matherr_:
    push ebx
    push edx
    mov ebx, eax
    call dword ptr [__RWD_matherr]
    test eax, eax
    jne _matherr_at_0077
    mov edx, dword ptr [ebx + 4]
    mov eax, dword ptr [ebx]
    call __rterrmsg_
    cmp dword ptr [ebx], 1
    jne _matherr_at_0072
    call __set_EDOM_
    jmp _matherr_at_0077
_matherr_at_0072:
    call __set_ERANGE_
_matherr_at_0077:
    fld qword ptr [ebx + 0x18]
    pop edx
    pop ebx
    ret
ps_module_end:
