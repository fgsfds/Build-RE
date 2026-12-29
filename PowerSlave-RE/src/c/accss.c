/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern int _dosret0(unsigned, int);
#pragma aux _dosret0 modify exact [eax];

/* DOS 4300h returns attributes in CX. A write request for a read-only
 * file sets the runtime status to 0600h. Carry fills the high word. */
extern unsigned check_access(unsigned, const char *, int);
#pragma aux check_access = "mov ah,43h" "int 21h" "jc done" "test bl,2" "jz done" \
    "test cl,1" "jz done" "mov al,0" "mov ah,6" "stc" "done:" "sbb ecx,ecx" "mov cx,ax" \
    "mov eax,ecx" \
    parm [eax] [edx] [ebx] value [eax] modify exact [eax ecx];

int access(const char *, int);

int _access(const char *path, int mode)
{
    return access(path, mode);
}

int access(const char *path, int mode)
{
    unsigned result = check_access(0, path, mode);
    unsigned status = result & 0xffff;
    return _dosret0(status, result >> 16);
}
