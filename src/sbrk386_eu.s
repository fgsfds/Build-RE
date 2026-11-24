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
    push esi
    push edi
    mov ebx, eax
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne sbrk386_at_001b
    cmp byte ptr [__ExtenderSubtype], 0
    je sbrk386_at_002b
sbrk386_at_001b:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 9
    {disp32} jne sbrk386_at_009f
sbrk386_at_002b:
    test ebx, ebx
    jle sbrk386_at_008a
    xor eax, eax
    {noimm8s} add ebx, 0xfff
    mov al, byte ptr [__Extender]
    {noimm8s} and bx, 0xf000
    cmp eax, 1
    jne sbrk386_at_006c
    mov eax, ebx
    sar eax, 0x10
    mov ecx, ebx
    mov ebx, eax
    mov ah, 5
    mov al, 1
    int 0x31
    sbb eax, eax
    inc eax
    je sbrk386_at_006a
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
sbrk386_at_006a:
    jmp sbrk386_at_0079
sbrk386_at_006c:
    {noimm8s} mov eax, 0x80004800
    int 0x21
    sbb ebx, ebx
    not ebx
    and eax, ebx
sbrk386_at_0079:
    test eax, eax
    jne sbrk386_at_00c3
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 5
    jmp sbrk386_at_0095
sbrk386_at_008a:
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 9
sbrk386_at_0095:
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
sbrk386_at_009f:
    cmp eax, 2
    jl sbrk386_at_00b7
    cmp eax, 8
    jg sbrk386_at_00b7
    xor eax, eax
    mov ax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
sbrk386_at_00b7:
    mov eax, dword ptr [__curbrk]
    add eax, ebx
    call __brk_
sbrk386_at_00c3:
    pop edi
    pop esi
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
    jb sbrk386_at_0133
    cmp byte ptr [__Extender], 0
    jne sbrk386_at_0145
    mov ebp, dword ptr [esp]
    add ebp, 0xf
    shr ebp, 4
    test ebp, ebp
    jne sbrk386_at_00f3
    {noimm8s} mov ebp, 0xfffffff
sbrk386_at_00f3:
    xor ebx, ebx
    mov ax, ds
    mov bx, ax
    mov ah, 0xed
    int 0x21
    shl eax, 0x1f
    {noimm8s} and edi, 0xffff
    or edi, eax
    mov eax, edi
    test edi, edi
    jge sbrk386_at_0120
    mov ebx, ebp
    mov es, edi
    mov ah, 0x4a
    int 0x21
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jl sbrk386_at_0133
sbrk386_at_0120:
    mov ax, ds
    mov ebx, ebp
sbrk386_at_0125:
    mov es, eax
    mov ah, 0x4a
    int 0x21
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jge sbrk386_at_017a
sbrk386_at_0133:
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 5
    {noimm8s} mov eax, 0xffffffff
    jmp sbrk386_at_0188
sbrk386_at_0145:
    mov ebx, dword ptr [esp]
    {noimm8s} add ebx, 0xfff
    shr ebx, 0xc
    test ebx, ebx
    jne sbrk386_at_015a
    {noimm8s} mov ebx, 0xfffff
sbrk386_at_015a:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne sbrk386_at_0175
    xor eax, eax
    mov al, byte ptr [__ExtenderSubtype]
    cmp eax, 1
    jne sbrk386_at_0175
    shl ebx, 8
sbrk386_at_0175:
    mov ax, ds
    jmp sbrk386_at_0125
sbrk386_at_017a:
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [__curbrk]
    mov dword ptr [__curbrk], ebx
sbrk386_at_0188:
    add esp, 4
    pop ebp
    pop es
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
