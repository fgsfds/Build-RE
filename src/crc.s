# Reconstructed crc.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
UpdateCRC_:
    xor edx, eax
    {noimm8s} and edx, 0xff
    mov edx, dword ptr [edx*2 + _CONTROL_JoystickPort + 2]
    sar eax, 8
    sar edx, 0x10
    xor eax, edx
    ret
CalculateCRC_:
    push ebx
    push ecx
    push esi
    mov ebx, eax
    mov esi, edx
    xor eax, eax
    xor edx, edx
    test esi, esi
    jbe crc_at_004c
crc_at_0027:
    xor ecx, ecx
    mov cl, byte ptr [ebx]
    xor ecx, eax
    {noimm8s} and ecx, 0xff
    sar eax, 8
    mov cx, word ptr [ecx*2 + _crc16tab]
    {noimm8s} and ecx, 0xffff
    inc ebx
    inc edx
    xor eax, ecx
    cmp edx, esi
    jb crc_at_0027
crc_at_004c:
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
