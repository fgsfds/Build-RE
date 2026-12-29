_chain_intr_:
    mov ecx, eax
    mov eax, edx
    mov esp, ebp
    xchg ecx, [ebp + 40]
    xchg eax, [ebp + 44]
    pop gs
    pop fs
    pop es
    pop ds
    pop edi
    pop esi
    pop ebp
    pop ebx
    pop ebx
    pop edx
    retf
