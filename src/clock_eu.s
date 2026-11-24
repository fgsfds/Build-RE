# Reconstructed clock module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
clock_value_:
    push edx
    sub esp, 0x1c
    mov ah, 0x2c
    mov edx, esp
    mov byte ptr [esp + 1], ah
    mov eax, esp
    call intdos_
    xor edx, edx
    mov dl, byte ptr [esp + 9]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    xor edx, edx
    shl eax, 2
    mov dl, byte ptr [esp + 8]
    add edx, eax
    mov eax, edx
    shl eax, 4
    sub eax, edx
    mov edx, eax
    xor eax, eax
    shl edx, 2
    mov al, byte ptr [esp + 0xd]
    add edx, eax
    mov eax, edx
    shl eax, 2
    sub eax, edx
    shl eax, 3
    add edx, eax
    xor eax, eax
    shl edx, 2
    mov al, byte ptr [esp + 0xc]
    add eax, edx
    add esp, 0x1c
    pop edx
    ret
__clock_init_:
    call clock_value_
    mov dword ptr [_clock_start], eax
    ret
__clock_:
    push ebx
    push ecx
    push edx
    call clock_value_
    mov ebx, dword ptr [_clock_start]
    mov edx, eax
    cmp eax, ebx
    jae clock_at_0080
    lea edx, [eax + 0x83d600]
clock_at_0080:
    mov ecx, dword ptr [_clock_start]
    mov eax, edx
    sub eax, ecx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
