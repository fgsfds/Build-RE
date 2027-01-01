; Same retrace and DAC loops as the C control, with the word
; alignment requested by the original WHASM module.
.386p
name whasm
_TEXT segment word public use32 'CODE'
assume cs:_TEXT
public wait_vertical_retrace_, write_vga_palette_

wait_vertical_retrace_ proc near
    xor edx,edx
    xor eax,eax
    xor dx,03dah
retrace_low:
    in al,dx
    test al,8
    jnz retrace_low
retrace_high:
    in al,dx
    test al,8
    jz retrace_high
    loop retrace_low
    cld
    ret
wait_vertical_retrace_ endp

; ESI addresses 256 RGB triples. The preceding wait clears ECX.
write_vga_palette_ proc near
    xor eax,eax
    mov edx,03c8h
    out dx,al
    mov edx,03c9h
    mov cx,256
next_color:
    lodsb
    out dx,al
    lodsb
    out dx,al
    lodsb
    out dx,al
    loop next_color
    cld
    ret
write_vga_palette_ endp

_TEXT ends
end
