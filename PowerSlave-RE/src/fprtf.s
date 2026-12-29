# Reconstructed fprtf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
file_putc_:
    push ebx
    mov ebx, eax
    mov eax, edx
    mov edx, dword ptr [ebx]
    call fputc_
    inc dword ptr [ebx + 0x10]
    pop ebx
    ret
__fprtf_:
    push ecx
    push esi
    push edi
    push ebp
    mov esi, eax
    mov ebp, dword ptr [eax + 0xc]
    mov ah, byte ptr [eax + 0xc]
    mov ecx, dword ptr [esi + 8]
    and ah, 0xcf
    and ebp, 0x30
    mov byte ptr [esi + 0xc], ah
    test ecx, ecx
    jne fprtf_at_0034
    mov eax, esi
    call __ioalloc_
fprtf_at_0034:
    mov cl, byte ptr [esi + 0xd]
    xor edi, edi
    test cl, 4
    je fprtf_at_0052
    mov ch, cl
    and ch, 0xfa
    mov al, ch
    mov byte ptr [esi + 0xd], ch
    or al, 1
    {noimm8s} mov edi, 1
    mov byte ptr [esi + 0xd], al
fprtf_at_0052:
    {noimm8s} mov ecx, OFFSET FLAT:file_putc_
    mov eax, esi
    call __prtf_
    mov edx, eax
    test edi, edi
    je fprtf_at_007c
    mov ah, byte ptr [esi + 0xd]
    and ah, 0xfa
    mov bl, ah
    mov byte ptr [esi + 0xd], ah
    or bl, 4
    mov eax, esi
    mov byte ptr [esi + 0xd], bl
    call __flush_
fprtf_at_007c:
    test byte ptr [esi + 0xc], 0x20
    je fprtf_at_0087
    {noimm8s} mov edx, 0xffffffff
fprtf_at_0087:
    mov edi, dword ptr [esi + 0xc]
    or edi, ebp
    mov eax, edx
    mov dword ptr [esi + 0xc], edi
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
