# Reconstructed localtim module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_localtime_:
    push ebx
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    call tzset_
    {noimm8s} mov eax, 0x63df
    mov ebx, dword ptr [_timezone]
    mov edi, dword ptr [edi]
    mov ecx, edx
    mov edx, edi
    call __brktime_
    mov eax, esi
    call __isindst_
    test eax, eax
    je localtim_at_004a
    {noimm8s} mov eax, 0x63df
    mov ebx, dword ptr [_timezone]
    mov edx, dword ptr [___dst_adjust]
    mov ecx, esi
    sub ebx, edx
    mov edx, edi
    call __brktime_
localtim_at_004a:
    mov eax, esi
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
localtime_:
    push edx
    {noimm8s} mov edx, OFFSET FLAT:_The_time
    call _localtime_
    pop edx
    ret
ps_module_end:
