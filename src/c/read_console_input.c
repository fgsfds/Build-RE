/* Consume a cached character before requesting echoed console input. */
extern int lot7p_console_lookahead;

unsigned char dos_read(void);
#pragma aux dos_read = "mov ah,1" "int 21h" value [al] modify exact [eax]

int lot7p_read_console_input(void)
{
    int saved = lot7p_console_lookahead;
    lot7p_console_lookahead = 0;
    if (saved) return saved;
    return dos_read();
}
