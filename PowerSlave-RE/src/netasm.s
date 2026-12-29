# Reconstructed netasm.asm module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_hmiINT386x:
    enter 4, 0
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push es
    push fs
    push gs
    push ds
    mov eax, dword ptr [ebp + 8]
    mov word ptr [ebp - 4], ax
    data16 mov word ptr [ebp - 2], ds
    mov ebx, dword ptr [ebp + 0xc]
    mov eax, dword ptr [ebx + 4]
    push eax
    mov eax, dword ptr [ebx]
    mov ecx, dword ptr [ebx + 8]
    mov edx, dword ptr [ebx + 0xc]
    mov esi, dword ptr [ebx + 0x10]
    mov edi, dword ptr [ebx + 0x14]
    mov ebx, dword ptr [ebp + 0x14]
    mov es, word ptr [ebx + 6]
    push es
    mov es, word ptr [ebx]
    pop ds
    pop ebx
    int 0x31
    push ebx
    push ds
    mov ds, word ptr [ebp - 2]
    mov ebx, dword ptr [ebp + 0x14]
    data16 mov word ptr [ebx], es
    data16 mov word ptr [ebx + 8], fs
    data16 mov word ptr [ebx + 0xa], gs
    pop es
    data16 mov word ptr [ebx + 6], es
    mov ebx, dword ptr [ebp + 0x10]
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 8], ecx
    mov dword ptr [ebx + 0xc], edx
    mov dword ptr [ebx + 0x10], esi
    mov dword ptr [ebx + 0x14], edi
    pop eax
    mov dword ptr [ebx + 4], eax
    pop ds
    pop gs
    pop fs
    pop es
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    leave
    ret
_hmiGetCS:
    mov ax, cs
    cwde
    ret
_hmiGetDS:
    mov ax, ds
    cwde
    ret
_hmiAllocateLinearMem:
    enter 0, 0
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {load} xor ebx, ebx
    {load} xor edx, edx
    mov ecx, dword ptr [ebp + 8]
    {noimm8s} mov eax, 0x504
    int 0x31
    jb netasm_at_00a5
    mov edi, dword ptr [ebp + 0xc]
    mov dword ptr [edi], ebx
    mov edi, dword ptr [ebp + 0x10]
    mov dword ptr [edi], esi
    {load} xor eax, eax
netasm_at_00a5:
    cwde
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    leave
    ret
_hmiMapPhysicalToLinear:
    enter 0, 0
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov eax, 0x508
    mov esi, dword ptr [ebp + 8]
    mov edx, dword ptr [ebp + 0xc]
    mov ecx, dword ptr [ebp + 0x10]
    shr ecx, 0xc
    {load} xor ebx, ebx
    int 0x31
    jb netasm_at_00ce
    {load} xor eax, eax
netasm_at_00ce:
    cwde
    pop esi
    pop edx
    pop ecx
    pop ebx
    leave
    ret
ps_module_end:
