extern unsigned _fstrlen(const char __far *);
#pragma intrinsic(_fstrlen);

unsigned runtime_fstrlen(const char __far *);
#pragma aux runtime_fstrlen "_fstrlen_" modify exact [eax];
unsigned runtime_fstrlen(const char __far *src)
{
    return _fstrlen(src);
}
