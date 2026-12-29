bits 32
cpu 386
mov word [gs:eax], 0x1234
mov word [gs:eax+0x12], 5
repne stosb
repne stosw
repne stosd
repne
stosw
mov word [eax], 0x1234
mov dword [gs:eax], 0x1234
mov word [fs:bx], 0x1234
bits 16
mov dword [gs:bx], 0x1234
cpu x64
bits 64
mov word [gs:rax], 0x1234
