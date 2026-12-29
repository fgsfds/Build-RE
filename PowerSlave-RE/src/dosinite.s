# Reconstructed dosinite module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__sys_init_387_emulator:
    push es
    push ecx
    push ebx
    push edx
    fninit
    push eax
    fnstcw word ptr [esp]
    pop eax
    cmp ah, 3
    je dosinite_at_0011
    inc ebp
dosinite_at_0011:
    or ebp, ebp
    je dosinite_at_001a
    call dosinite_at_0030
dosinite_at_001a:
    wait
    fninit
    fldcw word ptr [__8087cw]
    fldz
    fldz
    fldz
    fldz
    pop edx
    pop ebx
    pop ecx
    pop es
    ret
dosinite_at_0030:
    mov byte ptr [__8087], 3
    mov byte ptr [__iomode + 96], 1
    data16 smsw word ptr [__iomode + 94]
    and word ptr [__iomode + 94], 6
    sub esp, 8
    sidt [esp]
    mov ebx, dword ptr [esp + 2]
    add ebx, 0x38
    add esp, 8
    cmp byte ptr [__X32VM], 0
    je dosinite_at_0082
    call dosinite_at_00fb
    data16 mov es, word ptr [__x386_zero_base_selector]
    mov dword ptr es:[ebx], edx
    mov dword ptr es:[ebx + 4], ecx
    call dosinite_at_0165
    jmp dosinite_at_00fa
dosinite_at_0082:
    cmp byte ptr [__Extender], 0
    jne dosinite_at_00a6
    {noimm8s} mov ax, 0x2507
    push ds
    mov cx, cs
    mov ds, ecx
    lea edx, [__int7]
    int 0x21
    pop ds
    mov al, 4
    mov ah, 0xf3
    int 0x21
    jmp dosinite_at_00fa
dosinite_at_00a6:
    cmp byte ptr [__Extender], 9
    jne dosinite_at_00ce
    call dosinite_at_00fb
    mov dword ptr [ebx], edx
    mov dword ptr [ebx + 4], ecx
    {noimm8s} mov eax, 0xe02
    {noimm8s} mov ebx, 4
    mov ecx, dword ptr [__GDAptr]
    call dword ptr [ecx + 0x30]
    jmp dosinite_at_00fa
dosinite_at_00ce:
    cmp byte ptr [__Extender], 1
    jne dosinite_at_00e7
    mov dx, word ptr [__D16Infoseg]
    sub eax, eax
    call __hook387
    jmp dosinite_at_00fa
dosinite_at_00e7:
    sub dx, dx
    sub eax, eax
    call __hook387
    cmp al, 1
    je dosinite_at_00fa
    call dosinite_at_0118
dosinite_at_00fa:
    ret
dosinite_at_00fb:
    lea ecx, [__int7]
    mov dx, cs
    shl edx, 0x10
    mov dx, cx
    mov cx, cs
    and cl, 3
    shl cx, 0xd
    or ch, 0x8e
    ret
dosinite_at_0118:
    mov cl, 7
    {noimm8s} mov ax, 0x2502
    int 0x21
    mov dword ptr [__iomode + 88], ebx
    data16 mov word ptr [__iomode + 92], es
    cmp byte ptr [__Extender], 3
    mov cl, 7
    {noimm8s} mov ax, 0x2504
    push ds
    push cs
    pop ds
    jl dosinite_at_014f
    lea edx, [__int7_pl3]
    int 0x21
    pop ds
    call dosinite_at_0165
    jmp dosinite_at_0164
dosinite_at_014f:
    lea edx, [__int7]
    int 0x21
    pop ds
    mov ecx, cr0
    or ecx, 4
    and ecx, 0xfffffffd
    mov cr0, ecx
dosinite_at_0164:
    ret
dosinite_at_0165:
    xor ebx, ebx
    lea edx, [__iomode + 24]
    {noimm8s} mov ax, 0x2535
    int 0x21
    or dword ptr [__iomode + 24], 4
    and dword ptr [__iomode + 24], 0xfffffffd
    inc ebx
    int 0x21
    ret
__sys_fini_387_emulator:
    cmp byte ptr [__iomode + 96], 1
    je dosinite_at_018f
    ret
dosinite_at_018f:
    push ecx
    push ebx
    push edx
    mov al, byte ptr [__Extender]
    cmp byte ptr [__X32VM], 0
    je dosinite_at_01a7
    call dosinite_at_023a
    jmp dosinite_at_01f4
dosinite_at_01a7:
    cmp al, 9
    jne dosinite_at_01c0
    {noimm8s} mov eax, 0xe02
    {noimm8s} mov ebx, 0
    mov ecx, dword ptr [__GDAptr]
    call dword ptr [ecx + 0x30]
    jmp dosinite_at_01f4
dosinite_at_01c0:
    cmp al, 0
    jne dosinite_at_01d0
    mov ax, word ptr [__iomode + 94]
    mov ah, 0xf3
    int 0x21
    jmp dosinite_at_01f4
dosinite_at_01d0:
    cmp al, 1
    jne dosinite_at_01e4
    mov dx, word ptr [__D16Infoseg]
    sub eax, eax
    call __unhook387
    jmp dosinite_at_01f4
dosinite_at_01e4:
    sub edx, edx
    call __unhook387
    cmp al, 1
    je dosinite_at_01f4
    call dosinite_at_01ff
dosinite_at_01f4:
    mov byte ptr [__iomode + 96], 0
    pop edx
    pop ebx
    pop ecx
    ret
dosinite_at_01ff:
    mov cl, 7
    {noimm8s} mov ax, 0x2504
    mov edx, dword ptr [__iomode + 88]
    push ds
    data16 mov ds, word ptr [__iomode + 92]
    int 0x21
    pop ds
    cmp byte ptr [__Extender], 3
    jl dosinite_at_0226
    call dosinite_at_023a
    jmp dosinite_at_0239
dosinite_at_0226:
    mov ecx, cr0
    and ecx, 0xfffffff9
    mov dx, word ptr [__iomode + 94]
    or cx, dx
    mov cr0, ecx
dosinite_at_0239:
    ret
dosinite_at_023a:
    xor ebx, ebx
    lea edx, [__iomode + 24]
    {noimm8s} mov ax, 0x2535
    int 0x21
    xor ecx, ecx
    mov cx, word ptr [__iomode + 94]
    mov dword ptr [__iomode + 24], ecx
    inc ebx
    int 0x21
    ret
ps_module_end:
