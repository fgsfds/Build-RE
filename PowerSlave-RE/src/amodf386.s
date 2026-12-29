# Reconstructed amodf386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__ModF:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    mov esi, edx
    mov ebp, eax
    {disp8} mov eax, dword ptr [ebp]
    mov edx, dword ptr [ebp + 4]
    xchg esi, ebp
    {disp8} mov dword ptr [ebp], eax
    mov dword ptr [ebp + 4], edx
    mov ecx, edx
    {noimm8s} and ecx, 0x7ff00000
    je amodf386_at_002b
    {noimm8s} cmp ecx, 0x43300000
    jb amodf386_at_0039
    xchg ebp, esi
amodf386_at_002b:
    sub eax, eax
    mov dword ptr [ebp + 4], eax
    {disp8} mov dword ptr [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
amodf386_at_0039:
    mov edi, ecx
    shr ecx, 0x14
    {noimm8s} sub cx, 0x3ff
    jb amodf386_at_002b
    push edx
    sub eax, eax
    {noimm8s} mov edx, 0xfff00000
    cmp cl, 0x14
    jbe amodf386_at_005e
    sar edx, 0x15
    rcr eax, 1
    sub cl, 0x15
    sar eax, cl
    jmp amodf386_at_0060
amodf386_at_005e:
    sar edx, cl
amodf386_at_0060:
    and dword ptr [ebp + 4], edx
    {disp8} and dword ptr [ebp], eax
    not edx
    not eax
    mov ebp, esi
    and edx, dword ptr [ebp + 4]
    {disp8} and eax, dword ptr [ebp]
    call amodf386_at_00db
    pop esi
    or edx, edx
    je amodf386_at_0084
    {noimm8s} and esi, 0x80000000
    or edx, esi
amodf386_at_0084:
    mov dword ptr [ebp + 4], edx
    {disp8} mov dword ptr [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
__ZBuf2F:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    push edx
    mov esi, eax
    sub edx, edx
    sub ecx, ecx
    sub eax, eax
amodf386_at_009e:
    mov al, byte ptr [esi]
    cmp al, 0
    je amodf386_at_00c2
    mov edi, edx
    mov ebx, ecx
    add ecx, ecx
    adc edx, edx
    add ecx, ecx
    adc edx, edx
    add ecx, ebx
    adc edx, edi
    add ecx, ecx
    adc edx, edx
    and al, 0xf
    add ecx, eax
    adc edx, 0
    inc esi
    jmp amodf386_at_009e
amodf386_at_00c2:
    mov eax, ecx
    {noimm8s} mov edi, 0x43300000
    call amodf386_at_00db
    pop ebp
    mov dword ptr [ebp + 4], edx
    {disp8} mov dword ptr [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
amodf386_at_00db:
    sub esi, esi
    or esi, eax
    or esi, edx
    je amodf386_at_012b
    {noimm8s} test edx, 0xfff00000
    jne amodf386_at_00ff
amodf386_at_00eb:
    {noimm8s} sub edi, 0x100000
    add eax, eax
    adc edx, edx
    {noimm8s} test edx, 0xfff00000
    je amodf386_at_00eb
    jmp amodf386_at_0123
amodf386_at_00ff:
    {noimm8s} test edx, 0xffe00000
    je amodf386_at_0123
amodf386_at_0107:
    {noimm8s} add edi, 0x100000
    shr edx, 1
    rcr eax, 1
    rcr esi, 1
    {noimm8s} test edx, 0xffe00000
    jne amodf386_at_0107
    adc esi, esi
    adc eax, 0
    adc edx, 0
amodf386_at_0123:
    {noimm8s} and edx, 0xfffff
    or edx, edi
amodf386_at_012b:
    ret
ps_module_end:
