; Shared real-mode serial handler and data in LE object 2.
bits 16
cpu 386
org 0

SERIAL_BUFFER_CAPACITY equ 1024

rmhandler_:
    push ds
    push bx
    mov bx, 0xb800
    mov ds, bx
    sub bx, bx
    push ax
    push dx

poll_uart:
_com_port_low equ poll_uart + 1        ; Patched MOV BX immediate.
    mov bx, strict word 0
    lea dx, [bx + 2]
    in al, dx
    mov dx, bx
    test al, 1
    jnz short acknowledge_interrupt
    test al, 2
    jz short receive_byte

    cmp byte [cs:transmit_lock], 1
    jne short poll_uart
    mov bx, word [cs:transmit_head]
    mov al, byte [cs:bx + transmit_buffer]
    out dx, al
    inc bx
    cmp bx, word [cs:transmit_tail]
    jne short advance_transmit_head
    add dx, strict byte 1
    mov al, 1
    out dx, al
    mov word [cs:transmit_head], 0
    mov word [cs:transmit_tail], 0
    mov byte [cs:transmit_lock], 0
    jmp short poll_uart

advance_transmit_head:
    mov word [cs:transmit_head], bx
    jmp short poll_uart

receive_byte:
    mov byte [cs:receive_lock], 1
    in al, dx
    mov bx, word [cs:receive_head]
    inc bx
    cmp bx, strict word SERIAL_BUFFER_CAPACITY
    jl short store_received_byte
    sub bx, bx
store_received_byte:
    mov byte [cs:bx + receive_buffer], al
    mov word [cs:receive_head], bx
    mov byte [cs:receive_lock], 0
    jmp short poll_uart

acknowledge_interrupt:
    mov dx, 0x20
    mov al, dl
    out dx, al
    pop dx
    pop ax
    pop bx
    pop ds
    iret
rmhandler_end:

handler_reserved:
    times 18 db 0

receive_head:   dw 0
receive_tail:   dw 0
receive_lock:   db 0
receive_buffer: times SERIAL_BUFFER_CAPACITY db 0
receive_reserved:
    times 4 db 0

transmit_head:   dw 0
transmit_tail:   dw 0
transmit_lock:   db 0
transmit_buffer: times SERIAL_BUFFER_CAPACITY db 0
transmit_reserved:
    times 4 db 0

_REC_HEAD:   dw receive_head - rmhandler_
_REC_TAIL:   dw receive_tail - rmhandler_
_REC_LOCK:   dw receive_lock - rmhandler_
_REC_BUFFER: dw receive_buffer - rmhandler_
_TRX_HEAD:   dw transmit_head - rmhandler_
_TRX_TAIL:   dw transmit_tail - rmhandler_
_TRX_LOCK:   dw transmit_lock - rmhandler_
_TRX_BUFFER: dw transmit_buffer - rmhandler_
