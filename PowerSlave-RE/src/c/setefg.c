/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
/* Install the floating-point handlers in the printf and scanf slots. */
typedef struct Format Format;
typedef char __far *(*PrintFloat)(char *, char **, Format *);
typedef void (*ScanFloat)(const char *, double *);

extern char __far *_EFG_Format(char *, char **, Format *);
extern void __cnvs2d(const char *, double *);
extern PrintFloat __EFG_printf;
extern ScanFloat __EFG_scanf;

void __setEFGfmt(void)
{
    __EFG_printf = _EFG_Format;
    __EFG_scanf = __cnvs2d;
}
