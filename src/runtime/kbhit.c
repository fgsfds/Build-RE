extern int _cbyte;
extern signed char dos_keyboard_status(unsigned char);
#pragma aux dos_keyboard_status = "int 21h" parm [ah] value [al] modify exact [eax];

int kbhit(void)
{
    if (_cbyte)
        return 1;
    /* Preserve the signed AL result of DOS service 0Bh. */
    return dos_keyboard_status(0x0b);
}
