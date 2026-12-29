/* The DSP write port also reports the busy bit. Save AL in AH across
   the polling loop. The IN and OUT use the same wrapped 16-bit port. */
extern volatile unsigned short lot7p_dsp_base_port;
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)

extern void dsp_write(unsigned);
#pragma aux dsp_write = "mov ah,al" "mov dx,lot7p_dsp_base_port" "add dx,12" \
    "again:" "in al,dx" "test al,80h" "jnz again" "mov al,ah" "out dx,al" \
    parm [eax] modify exact [eax edx]
