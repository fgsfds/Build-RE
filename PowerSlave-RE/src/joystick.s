# Reconstructed joystick.ASM module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
JoyStick_Vals_:
    pushfw
    push ebp
    cli
    {noimm8s} mov dx, 0x201
    in al, dx
    out dx, al
    mov ah, byte ptr [_Joy_xb]
    mov ch, byte ptr [_Joy_yb]
    {load} xor si, si
    {load} xor di, di
    {load} xor bh, bh
    {noimm8s} mov ebp, 0x1388
joystick_at_0023:
    in al, dx
    dec ebp
    je joystick_at_003f
    nop
    nop
    nop
    nop
    {load} mov bl, al
    {load} and bl, ah
    {load} add si, bx
    {load} mov cl, bl
    {load} mov bl, al
    {load} and bl, ch
    {load} add di, bx
    {load} add cl, bl
    jne joystick_at_0023
joystick_at_003f:
    mov cl, byte ptr [_Joy_xs]
    shr si, cl
    mov cl, byte ptr [_Joy_ys]
    shr di, cl
    mov word ptr [_Joy_x], si
    mov word ptr [_Joy_y], di
    pop ebp
    popfw
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
