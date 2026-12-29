extern int _cbyte;

/* DOS input service 01h reads with echo. */
extern unsigned dos_read_console(unsigned char);
#pragma aux dos_read_console = "int 21h" parm [ah] value [eax] modify exact [eax];

int getche(void);
#pragma aux getche modify exact [eax];
int getche(void)
{
    int key = _cbyte;
    _cbyte = 0;
    if (!key)
        return dos_read_console(1) & 0xff;
    return key;
}
