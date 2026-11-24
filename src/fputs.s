# Reconstructed fputs module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fputs_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov ebx, edx
    cmp dword ptr [edx + 8], 0
    jne fputs_at_0016
    mov eax, ebx
    call __ioalloc_
fputs_at_0016:
    mov ah, byte ptr [ebx + 0xd]
    xor edi, edi
    test ah, 4
    je fputs_at_0032
    mov dl, ah
    and dl, 0xf9
    mov dh, dl
    or dh, 2
    {noimm8s} mov edi, 1
    mov byte ptr [ebx + 0xd], dh
fputs_at_0032:
    mov ebp, ecx
    xor esi, esi
fputs_at_0036:
    xor eax, eax
    mov al, byte ptr [ecx]
    test eax, eax
    je fputs_at_004d
    mov edx, ebx
    inc ecx
    call fputc_
    cmp eax, -1
    jne fputs_at_0036
    mov esi, eax
fputs_at_004d:
    test edi, edi
    je fputs_at_006b
    mov al, byte ptr [ebx + 0xd]
    and al, 0xf9
    mov ah, al
    or ah, 4
    mov byte ptr [ebx + 0xd], ah
    test esi, esi
    jne fputs_at_006b
    mov eax, ebx
    call __flush_
    mov esi, eax
fputs_at_006b:
    test esi, esi
    jne fputs_at_0073
    mov esi, ecx
    sub esi, ebp
fputs_at_0073:
    mov eax, esi
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
