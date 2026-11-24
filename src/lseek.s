# Reconstructed lseek module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_lseek_:
    push ecx
    push edi
    sub esp, 4
    mov ecx, eax
    mov eax, ebx
    mov edi, esp
    mov ebx, ecx
    mov ah, 0x42
    mov ecx, edx
    shr ecx, 0x10
    int 0x21
    # Keep operand-size prefix before segment override; CPU operation: mov word ptr ss:[edi], ax
    data16
    mov dword ptr ss:[edi], eax
    # Keep operand-size prefix before segment override; CPU operation: mov word ptr ss:[edi + 2], dx
    data16
    mov dword ptr ss:[edi + 2], edx
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jge lseek_at_0038
    {noimm8s} and eax, 0xffff
    call __set_errno_dos_
    {noimm8s} mov eax, 0xffffffff
    jmp lseek_at_003b
lseek_at_0038:
    mov eax, dword ptr [esp]
lseek_at_003b:
    add esp, 4
    pop edi
    pop ecx
    ret
ps_module_end:
