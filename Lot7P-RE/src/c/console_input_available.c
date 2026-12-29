/* A cached character returns 1. DOS function 0Bh returns signed AL (0 or -1). */
extern int lot7p_console_lookahead;

signed char dos_input_ready(void);
#pragma aux dos_input_ready = "mov ah,0bh" "int 21h" value [al] modify exact [eax]

int lot7p_console_input_available(void)
{
    if (lot7p_console_lookahead) return 1;
    return dos_input_ready();
}
