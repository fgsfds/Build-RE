; Poll the voice delay port with the original LOOPNE flags contract.
lot7p_voice_io_delay_:
    push ecx
    push edx
    mov ecx, 21
    mov dx, word ptr [_lot7p_voice_ports]
gf1_delay_poll:
    in al, dx
    loopne gf1_delay_poll
    pop edx
    pop ecx
    ret
