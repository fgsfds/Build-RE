# Reconstructed fputc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fputc_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebx, eax
    test byte ptr [edx + 0xc], 2
    jne fputc_at_0025
    {noimm8s} mov eax, 4
    call __set_errno_
    or byte ptr [edx + 0xc], 0x20
fputc_at_001b:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp fputc_at_009e
fputc_at_0025:
    cmp dword ptr [edx + 8], 0
    jne fputc_at_0032
    mov eax, edx
    call __ioalloc_
fputc_at_0032:
    {noimm8s} mov ecx, 0x400
    cmp ebx, 0xa
    jne fputc_at_006f
    mov al, byte ptr [edx + 0xc]
    {noimm8s} mov ecx, 0x600
    test al, 0x40
    jne fputc_at_006f
    or byte ptr [edx + 0xd], 0x10
    mov eax, dword ptr [edx]
    mov byte ptr [eax], 0xd
    mov esi, dword ptr [edx]
    inc esi
    mov edi, dword ptr [edx + 4]
    mov dword ptr [edx], esi
    inc edi
    mov ebp, dword ptr [edx + 0x14]
    mov dword ptr [edx + 4], edi
    cmp edi, ebp
    jne fputc_at_006f
    mov eax, edx
    call __flush_
    test eax, eax
    jne fputc_at_001b
fputc_at_006f:
    or byte ptr [edx + 0xd], 0x10
    mov eax, dword ptr [edx]
    mov byte ptr [eax], bl
    mov eax, dword ptr [edx]
    inc eax
    mov esi, dword ptr [edx + 4]
    mov dword ptr [edx], eax
    inc esi
    mov edi, dword ptr [edx + 0xc]
    mov dword ptr [edx + 4], esi
    test ecx, edi
    jne fputc_at_008f
    cmp esi, dword ptr [edx + 0x14]
    jne fputc_at_009a
fputc_at_008f:
    mov eax, edx
    call __flush_
    test eax, eax
    jne fputc_at_001b
fputc_at_009a:
    xor eax, eax
    mov al, bl
fputc_at_009e:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
