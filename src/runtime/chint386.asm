; Restore the saved interrupt frame and transfer to the previous handler at DX:EAX.
bits 32

segment _TEXT public use32 class=CODE align=2
global _chain_intr_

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

segment _DATA public use32 class=DATA align=2
