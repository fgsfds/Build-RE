/* Install the floating-point handlers in the printf and scanf dispatch slots. */
typedef void (*callback)(void);

extern void _EFG_Format(void);
extern void __cnvs2d(void);
extern callback __EFG_printf;
extern callback __EFG_scanf;

void __setEFGfmt(void)
{
    __EFG_printf = _EFG_Format;
    __EFG_scanf = __cnvs2d;
}
