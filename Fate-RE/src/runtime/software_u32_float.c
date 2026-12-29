/* Convert to a single-precision bit pattern without rounding. */
extern void scan_high_bit(unsigned long);
#pragma aux scan_high_bit = "bsr ecx,eax" parm [eax] modify exact [ecx];
extern unsigned long eax_value(void);
#pragma aux eax_value = value [eax] modify exact [];
extern void in_eax(unsigned long);
#pragma aux in_eax = parm [eax] modify exact [];
extern unsigned long ecx_value(void);
#pragma aux ecx_value = value [ecx] modify exact [];
extern void in_ecx(unsigned long);
#pragma aux in_ecx = parm [ecx] modify exact [];
extern unsigned char cl_value(void);
#pragma aux cl_value = value [cl] modify exact [];
extern unsigned char ch_value(void);
#pragma aux ch_value = value [ch] modify exact [];
extern void in_cl(unsigned char);
#pragma aux in_cl = parm [cl] modify exact [];
extern void in_ch(unsigned char);
#pragma aux in_ch = parm [ch] modify exact [];
extern unsigned long _lrotl(unsigned long, unsigned);
#pragma intrinsic(_lrotl)
extern void skip_zero_float(void);
#pragma aux skip_zero_float = "or eax,eax" "db 74h, 26h" /* marker-rel8 +1,+2 */ modify exact [];

/* The zero path goes directly to RET. A tail call lets Watcom save ECX
 * only on the nonzero path, where BSR and the exponent both use it. */
static unsigned long convert_nonzero(unsigned long);
#pragma aux convert_nonzero parm [eax] modify exact [eax];

unsigned long u32_to_float(unsigned long);
#pragma aux u32_to_float modify exact [eax];
unsigned long u32_to_float(unsigned long value)
{
    skip_zero_float();
    return convert_nonzero(value);
}

static unsigned long convert_nonzero(unsigned long value)
{
    scan_high_bit(value);
    /* Preserve the bit index in CH while CL becomes the rotate count. */
    in_ch(cl_value());
    /* Align the highest set bit with the implicit leading mantissa bit. */
    in_cl(-cl_value());
    in_cl(cl_value() + 23);
    in_cl(cl_value() & 31);
    /* Watcom rotates by the low five bits without clearing CH. */
    in_eax(_lrotl(eax_value(), ecx_value()) & 0x7fffffUL);
    /* Recover the highest set bit and pack the biased exponent. */
    in_cl(ch_value());
    in_cl(cl_value() + 127);
    in_ecx(ecx_value() & 255UL);
    in_ecx(ecx_value() << 23);
    in_eax(eax_value() | ecx_value());
    return eax_value();
}
