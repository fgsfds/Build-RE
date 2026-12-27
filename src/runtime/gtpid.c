/* DOS uses the program segment prefix as the process identifier. */
extern unsigned _psp;

unsigned getpid(void)
{
    return _psp;
}
