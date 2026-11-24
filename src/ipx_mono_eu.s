# Reconstructed mono.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
monoStringOut_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    mov dword ptr [ebp - 0x10], eax
    mov dword ptr [ebp - 0xc], edx
    mov dword ptr [ebp - 8], ebx
    {noimm8s} mov dword ptr [ebp - 4], 0xb0000
    {noimm8s} imul edx, dword ptr [ebp - 0xc], 0xa0
    mov eax, dword ptr [ebp - 0x10]
    add eax, eax
    add eax, edx
    add dword ptr [ebp - 4], eax
ipx_mono_at_002d:
    mov eax, dword ptr [ebp - 8]
    cmp byte ptr [eax], 0
    je ipx_mono_at_0050
    mov edx, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov dl, byte ptr [edx]
    mov byte ptr [eax], dl
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 7
    jmp ipx_mono_at_002d
ipx_mono_at_0050:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
monoDecimalOut_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    mov dword ptr [ebp - 0xc], eax
    mov dword ptr [ebp - 4], edx
    mov dword ptr [ebp - 8], ebx
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 24136
    mov edx, dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0xc]
    call monoStringOut_
    {noimm8s} mov ebx, 0xa
    lea edx, [ebp - 0x18]
    mov eax, dword ptr [ebp - 8]
    call _itoa_
    lea ebx, [ebp - 0x18]
    mov edx, dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0xc]
    call monoStringOut_
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
monoClearScreen_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    {noimm8s} mov dword ptr [ebp - 4], 0xb0000
    {noimm8s} mov dword ptr [ebp - 8], 0
ipx_mono_at_00bd:
    {noimm8s} cmp dword ptr [ebp - 8], 0x800
    jl ipx_mono_at_00d0
    jmp ipx_mono_at_00de
ipx_mono_at_00c8:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp ipx_mono_at_00bd
ipx_mono_at_00d0:
    mov eax, dword ptr [ebp - 4]
    add dword ptr [ebp - 4], 2
    {noimm8s} mov word ptr [eax], 0x720
    jmp ipx_mono_at_00c8
ipx_mono_at_00de:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
