# Reconstructed sbrk386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
sbrk_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    cmp byte ptr [__Extender], 1
    jne sbrk386_at_0019
    cmp byte ptr [__ExtenderSubtype], 0
    je sbrk386_at_0028
sbrk386_at_0019:
    mov dh, byte ptr [__Extender]
    cmp dh, 9
    {disp32} jne sbrk386_at_0096
sbrk386_at_0028:
    test ecx, ecx
    jle sbrk386_at_0084
    {noimm8s} add ecx, 0xfff
    mov al, byte ptr [__Extender]
    {noimm8s} and cx, 0xf000
    cmp al, 1
    jne sbrk386_at_0064
    mov eax, ecx
    sar eax, 0x10
    mov ebx, eax
    mov ah, 5
    mov al, 1
    int 0x31
    sbb eax, eax
    inc eax
    je sbrk386_at_0062
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
sbrk386_at_0062:
    jmp sbrk386_at_0073
sbrk386_at_0064:
    mov ebx, ecx
    {noimm8s} mov eax, 0x80004800
    int 0x21
    sbb ebx, ebx
    not ebx
    and eax, ebx
sbrk386_at_0073:
    test eax, eax
    jne sbrk386_at_00b9
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 5
    jmp sbrk386_at_008f
sbrk386_at_0084:
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 9
sbrk386_at_008f:
    {noimm8s} mov eax, 0xffffffff
    jmp sbrk386_at_00b9
sbrk386_at_0096:
    cmp dh, 2
    jb sbrk386_at_00ad
    cmp dh, 8
    ja sbrk386_at_00ad
    xor eax, eax
    mov eax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
sbrk386_at_00ad:
    mov eax, dword ptr [__curbrk]
    add eax, ecx
    call __brk_
sbrk386_at_00b9:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__brk_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push es
    push ebp
    push eax
    cmp eax, dword ptr [__STACKTOP]
    jb sbrk386_at_0126
    cmp byte ptr [__Extender], 0
    jne sbrk386_at_0138
    mov ebp, dword ptr [esp]
    add ebp, 0xf
    shr ebp, 4
    test ebp, ebp
    jne sbrk386_at_00ea
    {noimm8s} mov ebp, 0xfffffff
sbrk386_at_00ea:
    xor ebx, ebx
    mov eax, ds
    mov bx, ax
    mov ah, 0xed
    int 0x21
    shl eax, 0x1f
    {noimm8s} and edi, 0xffff
    or edi, eax
    test edi, edi
    jge sbrk386_at_0114
    mov es, edi
    mov ebx, ebp
    mov ah, 0x4a
    int 0x21
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jl sbrk386_at_0126
sbrk386_at_0114:
    mov eax, ds
    mov es, eax
    mov ebx, ebp
sbrk386_at_011a:
    mov ah, 0x4a
    int 0x21
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jge sbrk386_at_0169
sbrk386_at_0126:
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 5
    {noimm8s} mov eax, 0xffffffff
    jmp sbrk386_at_0177
sbrk386_at_0138:
    mov ebx, dword ptr [esp]
    {noimm8s} add ebx, 0xfff
    shr ebx, 0xc
    test ebx, ebx
    jne sbrk386_at_014d
    {noimm8s} mov ebx, 0xfffff
sbrk386_at_014d:
    mov dl, byte ptr [__Extender]
    cmp dl, 1
    jne sbrk386_at_0163
    cmp dl, byte ptr [__ExtenderSubtype]
    jne sbrk386_at_0163
    shl ebx, 8
sbrk386_at_0163:
    mov eax, ds
    mov es, eax
    jmp sbrk386_at_011a
sbrk386_at_0169:
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [__curbrk]
    mov dword ptr [__curbrk], ebx
sbrk386_at_0177:
    add esp, 4
    pop ebp
    pop es
    {disp32} jmp sbrk386_at_00b9
ps_module_end:
