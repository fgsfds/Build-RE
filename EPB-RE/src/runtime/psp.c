/* The DOS startup record supplies the program segment prefix. */
extern unsigned _psp;

unsigned get_psp(void)
{
    return _psp;
}
