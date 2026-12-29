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
    mov edi, esp
    mov al, bl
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
    mov edx, eax
    test eax, eax
    jge lseek_at_003a
    xor eax, eax
    mov ax, dx
    call __set_errno_dos_
    {noimm8s} mov eax, 0xffffffff
    jmp lseek_at_003d
lseek_at_003a:
    mov eax, dword ptr [esp]
lseek_at_003d:
    add esp, 4
    pop edi
    pop ecx
    ret
ps_module_end:
