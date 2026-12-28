/* Check file access with the DOS 43h attribute service. */
extern int dosret0(int code, int flag);
#pragma aux dosret0 parm [eax] [edx] value [eax] modify exact [eax];

/* The library's access and _access names share offset zero. The three
 * short branches to +29 stay inside this frame. Watcom saves and restores
 * EBX and ECX across both the attribute check and error translation. */
int access(const char *path, int mode);
#pragma aux access parm [eax] [edx] value [eax] modify exact [eax edx];

/* DOS 43h returns the attribute word in CX and sets carry on error. */
extern void dos_get_attributes(void);
#pragma aux dos_get_attributes = "int 21h" "db 72h, 0fh" /* marker-rel8 +2,+3 */ modify exact [eax ecx];

extern unsigned char access_ah(unsigned char);
#pragma aux access_ah = "" parm [ah] value [ah] modify exact [];
extern void access_carry(void);
#pragma aux access_carry = "stc" modify exact [];
extern void deny_access(void);
#pragma aux deny_access = "mov al,0" modify exact [eax];

extern unsigned short access_ax_word(void);
#pragma aux access_ax_word = value [ax] modify exact [];
extern unsigned short access_cx_word(unsigned short);
#pragma aux access_cx_word = "" parm [cx] value [cx] modify exact [];
extern void translate_carry(void);
#pragma aux translate_carry = "sbb ecx,ecx" modify exact [ecx];

extern unsigned long from_cx(void);
#pragma aux from_cx = value [ecx] modify exact [];
extern void in_ax(unsigned long);
#pragma aux in_ax = parm [eax] modify exact [];
extern unsigned long from_bx(void);
#pragma aux from_bx = value [ebx] modify exact [];
extern void in_bx(unsigned long);
#pragma aux in_bx = parm [ebx] modify exact [];
extern void in_dx(unsigned long);
#pragma aux in_dx = parm [edx] modify exact [];

/* End the live range of the packed value in ECX before splitting it. */
extern unsigned long copy_to_ax(unsigned long);
#pragma aux copy_to_ax = "" parm [eax] value [eax] modify exact [ecx];

int access(const char *path, int mode)
{
    unsigned long status;

    in_bx(mode);
    in_dx((unsigned long)path);
    in_ax(0);
    access_ah(0x43);
    dos_get_attributes();
    /* A DOS error skips both tests with carry set. On success the tests
     * clear carry unless a write was requested on a read-only file. */
    if ((from_bx() & 2) && (from_cx() & 1)) {
        deny_access();
        access_ah(6);
        access_carry();
    }
    /* SBB expands carry into the upper word. AX replaces the low word. */
    translate_carry();
    access_cx_word(access_ax_word());
    status = copy_to_ax(from_cx());
    in_dx(status);
    in_bx(status & 0xffffUL);
    return dosret0(from_bx(), status >> 16);
}
