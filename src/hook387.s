# Reconstructed hook387 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__hook387:
    push ebx
    push ecx
    push esi
    push edi
    push es
    push ebp
    push edx
    mov ebp, eax
    {noimm8s} mov ax, 0x1600
    int 0x2f
    test al, al
    je hook387_at_0066
    cmp al, 0x80
    je hook387_at_0066
    xor al, al
    xor edx, edx
    xor ecx, ecx
    xor ebx, ebx
    mov ah, 0xfa
    int 0x2f
    {noimm8s} cmp ax, 0x666
    jne hook387_at_0066
    mov al, 0x22
    xor edx, edx
    xor ecx, ecx
    xor ebx, ebx
    mov ah, 0xfa
    int 0x2f
    test ax, ax
    jne hook387_at_0066
    mov dh, 1
    mov al, 0x1e
    xor ecx, ecx
    xor ebx, ebx
    mov byte ptr [_has_wgod_emu], dh
    xor edx, edx
    mov ah, 0xfa
    int 0x2f
    mov eax, cs
    {noimm8s} mov ebx, OFFSET FLAT:_FPArea
    mov edx, eax
    mov ecx, ebx
    mov al, 0x20
    shr ecx, 0x10
    mov ah, 0xfa
    int 0x2f
    mov al, 1
    jmp hook387_at_00c0
hook387_at_0066:
    mov edx, dword ptr [esp]
    test ebp, ebp
    jne hook387_at_0072
    test dx, dx
    je hook387_at_00be
hook387_at_0072:
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 25392
    {noimm8s} mov eax, 0xa00
    push es
    int 0x31
    sbb eax, eax
    pop es
    test eax, eax
    jne hook387_at_00be
    {noimm8s} mov eax, 7
    {noimm8s} mov ebx, OFFSET FLAT:__int7
    mov ecx, cs
    call _dos_setvect_
    mov es, word ptr [esp]
    mov ah, byte ptr es:[ebp + 0x40]
    mov byte ptr es:[ebp + 0x3e], 1
    or ah, 4
    mov byte ptr es:[ebp + 0x40], ah
    mov eax, cr0
    or al, 4
    mov dl, 1
    mov cr0, eax
    mov ah, 0x30
    int 0x21
    mov byte ptr [_hooked], dl
hook387_at_00be:
    xor al, al
hook387_at_00c0:
    add esp, 4
    pop ebp
    pop es
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
__unhook387:
    push ebx
    push ecx
    push es
    mov es, edx
    mov dl, byte ptr [_has_wgod_emu]
    test dl, dl
    je hook387_at_00f9
    mov eax, cs
    mov edx, eax
    xor ecx, ecx
    xor ebx, ebx
    mov al, 0x21
    mov ah, 0xfa
    int 0x2f
    mov al, 0x1f
    xor edx, edx
    xor ecx, ecx
    xor ebx, ebx
    mov ah, 0xfa
    int 0x2f
    mov al, 1
    pop es
    pop ecx
    pop ebx
    ret
hook387_at_00f9:
    cmp byte ptr [_hooked], 0
    je hook387_at_011d
    mov bl, byte ptr es:[eax + 0x40]
    mov byte ptr es:[eax + 0x3e], dl
    and bl, 0xfb
    mov byte ptr es:[eax + 0x40], bl
    mov eax, cr0
    and al, 0xfb
    mov cr0, eax
    mov ah, 0x30
    int 0x21
hook387_at_011d:
    xor al, al
    pop es
    pop ecx
    pop ebx
    ret
ps_module_end:
