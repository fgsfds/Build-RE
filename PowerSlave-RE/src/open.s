# Reconstructed open module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
open_:
    push ebx
    push edx
    lea eax, [esp + 0x14]
    add eax, 4
    mov eax, dword ptr [eax - 4]
    push eax
    push 0
    mov edx, dword ptr [esp + 0x18]
    push edx
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    call sopen_
    add esp, 0x10
    pop edx
    pop ebx
    ret
sopen_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x24]
open_at_0030:
    cmp byte ptr [esi], 0x20
    jne open_at_0038
    inc esi
    jmp open_at_0030
open_at_0038:
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} and eax, 0x83
    mov dword ptr [esp], eax
    mov dl, byte ptr [esp + 0x2c]
    mov al, byte ptr [esp]
    or al, dl
    mov edx, esi
    {noimm8s} mov edi, 0xffffffff
    mov ah, 0x3d
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp + 4], eax
    test eax, eax
    jl open_at_006b
    xor edi, edi
    mov di, word ptr [esp + 4]
open_at_006b:
    mov dh, byte ptr [esp + 0x28]
    test dh, 3
    {disp32} je open_at_00e5
    cmp edi, -1
    je open_at_00e5
    mov eax, edi
    call isatty_
    test eax, eax
    jne open_at_00e5
    test byte ptr [esp + 0x29], 4
    je open_at_00ad
    mov ebx, edi
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
    {noimm8s} mov eax, 7
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp open_at_01e0
open_at_00ad:
    test dh, 0x40
    je open_at_00e5
    lea edx, [esp + 8]
    mov ebx, edi
    xor ecx, ecx
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp + 4], eax
    test eax, eax
    jge open_at_00e5
    mov ebx, edi
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
open_at_00d4:
    xor eax, eax
    mov ax, word ptr [esp + 4]
    call __set_errno_dos_
    {disp32} jmp open_at_01e0
open_at_00e5:
    cmp edi, -1
    {disp32} jne open_at_0173
    test byte ptr [esp + 0x28], 0x20
    je open_at_00d4
    cmp word ptr [esp + 4], 2
    jne open_at_00d4
    lea eax, [esp + 0x30]
    add eax, 4
    mov eax, dword ptr [eax - 4]
    test eax, eax
    jne open_at_0110
    {noimm8s} mov eax, 0x180
open_at_0110:
    xor eax, dword ptr [___umaskval]
    xor ecx, ecx
    test al, 0x80
    jne open_at_0121
    {noimm8s} mov ecx, 1
open_at_0121:
    mov edx, esi
    {noimm8s} and ecx, 0xff
    mov ah, 0x3c
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp + 4], eax
    test eax, eax
    jl open_at_00d4
    mov ebx, dword ptr [esp + 4]
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp + 4], eax
    test eax, eax
    jl open_at_00d4
    mov al, byte ptr [esp]
    mov ch, byte ptr [esp + 0x2c]
    mov edx, esi
    or al, ch
    mov ah, 0x3d
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp + 4], eax
    test eax, eax
    {disp32} jl open_at_00d4
    xor edi, edi
    mov di, word ptr [esp + 4]
open_at_0173:
    mov eax, edi
    call __IOMode_
    and al, 0x3c
    mov edx, eax
    mov eax, edi
    call isatty_
    test eax, eax
    je open_at_018c
    or dh, 0x20
open_at_018c:
    and byte ptr [esp], 0x7f
    cmp dword ptr [esp], 2
    jne open_at_0199
    or dl, 3
open_at_0199:
    cmp dword ptr [esp], 0
    jne open_at_01a2
    or dl, 1
open_at_01a2:
    cmp dword ptr [esp], 1
    jne open_at_01ab
    or dl, 2
open_at_01ab:
    test byte ptr [esp + 0x28], 0x10
    je open_at_01b5
    or dl, 0x80
open_at_01b5:
    mov eax, edx
    mov bl, byte ptr [esp + 0x29]
    or al, 0x40
    test bl, 3
    je open_at_01c9
    test bl, 2
    je open_at_01d7
    jmp open_at_01d5
open_at_01c9:
    {noimm8s} cmp dword ptr [__fmode], 0x200
    jne open_at_01d7
open_at_01d5:
    mov edx, eax
open_at_01d7:
    mov eax, edi
    call __SetIOMode_
    mov eax, edi
open_at_01e0:
    add esp, 0xc
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__set_binary_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    mov esi, eax
    call __IOMode_
    or al, 0x40
    mov ebx, eax
    mov eax, esi
    mov edx, ebx
    call __SetIOMode_
    test bh, 0x20
    je open_at_0244
    mov ebx, esi
    mov al, 0
    mov ah, 0x44
    int 0x21
    rcl edx, 1
    ror edx, 1
    mov dword ptr [esp], edx
    test edx, edx
    jge open_at_0229
open_at_021c:
    xor eax, eax
    mov ax, word ptr [esp]
    call __set_errno_dos_
    jmp open_at_0246
open_at_0229:
    mov dl, byte ptr [esp]
    mov ebx, esi
    or dl, 0x20
    mov dh, 0
    mov al, 1
    mov ah, 0x44
    int 0x21
    rcl edx, 1
    ror edx, 1
    mov dword ptr [esp], edx
    test edx, edx
    jl open_at_021c
open_at_0244:
    xor eax, eax
open_at_0246:
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
