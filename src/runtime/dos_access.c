/* Check file access with the DOS 43h attribute service. */
extern int dosret0(int code, int flag);
#pragma aux dosret0 parm [eax] [edx] value [eax] modify exact [eax];

/* These stages share the caller's frame. EAX enters with the filename and
 * EDX with the mode. Watcom saves EBX and ECX in the first stage.
 * The translation stage falls through from the check, consumes carry,
 * and restores both registers before returning to the caller. */
void access(void);
#pragma aux access modify exact [eax edx];
void access_translate(void);
#pragma aux access_translate aborts modify exact [eax edx];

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


extern void restore_access_registers(void);
#pragma aux restore_access_registers = "pop ecx" "pop ebx" "ret" modify exact [];

extern unsigned long from_cx(void);
#pragma aux from_cx = value [ecx] modify exact [];
extern unsigned long from_ax(void);
#pragma aux from_ax = value [eax] modify exact [];
extern void in_ax(unsigned long);
#pragma aux in_ax = parm [eax] modify exact [];
extern unsigned long from_bx(void);
#pragma aux from_bx = value [ebx] modify exact [];
extern void in_bx(unsigned long);
#pragma aux in_bx = parm [ebx] modify exact [];
extern unsigned long from_dx(void);
#pragma aux from_dx = value [edx] modify exact [];
extern void in_dx(unsigned long);
#pragma aux in_dx = parm [edx] modify exact [];

void access(void)
{
    in_bx(from_dx());
    in_dx(from_ax());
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
    access_translate();
}

/* Conservative clobbers keep the compiler from coalescing the result copies. */
extern void copy_to_ax(unsigned long);
#pragma aux copy_to_ax = "" parm [eax] modify exact [ecx];
extern void copy_to_bx(unsigned long);
#pragma aux copy_to_bx = "" parm [ebx] modify exact [ebx];
void access_translate(void)
{
    translate_carry();
    access_cx_word(access_ax_word());
    copy_to_ax(from_cx());
    copy_to_bx(from_ax());
    in_dx(from_ax());
    in_bx(from_bx() & 0xffffUL);
    in_dx(from_dx() >> 16);
    in_ax(from_bx());
    dosret0(from_ax(), from_dx());
    restore_access_registers();
}
