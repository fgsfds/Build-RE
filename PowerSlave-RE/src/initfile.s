# Reconstructed initfile module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__InitFiles_:
    push ebx
    push ecx
    push edx
    mov ah, byte ptr [___iob + 65]
    and ah, 0xf8
    mov dl, ah
    mov byte ptr [___iob + 65], ah
    or dl, 4
    {noimm8s} mov ecx, OFFSET FLAT:___iob
    mov byte ptr [___iob + 65], dl
    jmp initfile_at_0067
initfile_at_0024:
    {noimm8s} mov eax, 8
    call _nmalloc_
    mov ebx, eax
    test eax, eax
    jne initfile_at_0053
    {noimm8s} mov eax, 8
    call _nmalloc_
    mov ebx, eax
    test eax, eax
    jne initfile_at_0053
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25344
    {noimm8s} mov edx, 1
    call __fatal_runtime_error_
initfile_at_0053:
    mov edx, dword ptr [___OpenStreams]
    mov dword ptr [ebx + 4], ecx
    mov dword ptr [___OpenStreams], ebx
    add ecx, 0x1a
    mov dword ptr [ebx], edx
initfile_at_0067:
    mov edx, dword ptr [ecx + 0xc]
    test edx, edx
    jne initfile_at_0024
    mov dword ptr [___ClosedStreams], edx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
