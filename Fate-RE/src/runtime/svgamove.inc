%macro window_step 4
    db %%resume - %1
%1:
    %2 di, %3
    jnc short %%resume
    push eax
    mov al, byte ss:[__VGAPage]
    %4 al
    call dword [__SetVGAPage]
    pop eax
%%resume:
    ret
%endmacro

; The first two moves stay in one window. The other callbacks
; use carry from the low-word update to detect a 64 KiB boundary.
    db _MoveUp100_.fragment_end - _MoveUp100_
_MoveUp100_:
    sub edi, 100
.fragment_end:
    ret

    db _MoveDown100_.fragment_end - _MoveDown100_
_MoveDown100_:
    add edi, 100
.fragment_end:
    ret

    window_step _MoveUp128_,    sub, 128,  dec
    window_step _MoveDown128_,  add, 128,  inc
    window_step _MoveLeft256_,  sub, 1,    dec
    window_step _MoveRight256_, add, 1,    inc
    window_step _MoveUp640_,    sub, 640,  dec
    window_step _MoveDown640_,  add, 640,  inc
    window_step _MoveUp800_,    sub, 800,  dec
    window_step _MoveDown800_,  add, 800,  inc
    window_step _MoveUp1024_,   sub, 1024, dec
    window_step _MoveDown1024_, add, 1024, inc
