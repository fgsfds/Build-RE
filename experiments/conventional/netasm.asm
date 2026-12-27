; Rebuild the HMI DPMI helpers with Turbo Assembler.
.386
_TEXT segment dword public use32 'CODE'
assume cs:_TEXT
public _hmiINT386x
public _hmiGetCS
public _hmiGetDS
public _hmiAllocateLinearMem
public _hmiMapPhysicalToLinear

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
    mov word ptr [ebp - 2], ds
    mov ebx, dword ptr [ebp + 0ch]
    mov eax, dword ptr [ebx + 4]
    push eax
    mov eax, dword ptr [ebx]
    mov ecx, dword ptr [ebx + 8]
    mov edx, dword ptr [ebx + 0ch]
    mov esi, dword ptr [ebx + 010h]
    mov edi, dword ptr [ebx + 014h]
    mov ebx, dword ptr [ebp + 014h]
    mov es, word ptr [ebx + 6]
    push es
    mov es, word ptr [ebx]
    pop ds
    pop ebx
    int 031h
    push ebx
    push ds
    mov ds, word ptr [ebp - 2]
    mov ebx, dword ptr [ebp + 014h]
    mov word ptr [ebx], es
    mov word ptr [ebx + 8], fs
    mov word ptr [ebx + 0ah], gs
    pop es
    mov word ptr [ebx + 6], es
    mov ebx, dword ptr [ebp + 010h]
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 8], ecx
    mov dword ptr [ebx + 0ch], edx
    mov dword ptr [ebx + 010h], esi
    mov dword ptr [ebx + 014h], edi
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
    xor ebx, ebx
    xor edx, edx
    mov ecx, dword ptr [ebp + 8]
    mov eax, 0504h
    int 031h
    jb alloc_done
    mov edi, dword ptr [ebp + 0ch]
    mov dword ptr [edi], ebx
    mov edi, dword ptr [ebp + 010h]
    mov dword ptr [edi], esi
    xor eax, eax
alloc_done:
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
    mov eax, 0508h
    mov esi, dword ptr [ebp + 8]
    mov edx, dword ptr [ebp + 0ch]
    mov ecx, dword ptr [ebp + 010h]
    shr ecx, 0ch
    xor ebx, ebx
    int 031h
    jb map_done
    xor eax, eax
map_done:
    cwde
    pop esi
    pop edx
    pop ecx
    pop ebx
    leave
    ret
_TEXT ends
end
