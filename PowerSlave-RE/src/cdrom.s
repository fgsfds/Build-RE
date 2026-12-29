# Reconstructed cdrom.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
checkcdrom_:
    push edx
    push esi
    push edi
    {noimm8s} sub esp, 0x100
    call check_mscdex_
    mov edx, eax
    call GetCDDeviceStatus_
    test ah, 8
    jne cdrom_at_0051
    call DataTrackOnCD_
    test eax, eax
    je cdrom_at_0051
    mov edi, esp
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 13964
    add dl, 0x41
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    mov eax, esp
    mov byte ptr [esp], dl
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13975
    call fopen_
    test eax, eax
    je cdrom_at_0051
    call fclose_
    {noimm8s} mov eax, 1
    jmp cdrom_at_0053
cdrom_at_0051:
    xor eax, eax
cdrom_at_0053:
    {noimm8s} add esp, 0x100
    pop edi
    pop esi
    pop edx
    ret
GetCDDriveLetter_:
    call checkcdrom_
    test ax, ax
    jne cdrom_at_0068
    ret
cdrom_at_0068:
    call check_mscdex_
    test ax, ax
    jne cdrom_at_0073
    ret
cdrom_at_0073:
    {noimm8s} add eax, 0x41
    ret
ps_module_end:
