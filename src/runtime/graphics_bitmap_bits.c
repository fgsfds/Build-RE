/* The bitmap driver leaves DS on the source and ES on the destination.
 * /zdf keeps the two callback stores relative to SS (DGROUP).
 * The shifter consumes one input byte and the low byte of lookahead.
 * Its caller enters these loops with a nonzero byte count in EBX. */
extern unsigned char next_shifted(void);
#pragma aux next_shifted = "lodsw" "dec esi" "xchg al,ah" "shr ax,cl" value [al] modify exact [eax esi];
extern unsigned destination(void);
#pragma aux destination = "" value [edi] modify exact [];
extern void set_destination(unsigned);
#pragma aux set_destination = "" parm [edi] modify exact [edi];

extern void and_byte(unsigned char);
#pragma aux and_byte = "and byte ptr es:[edi],al" parm [al] modify exact [];
extern void or_byte(unsigned char);
#pragma aux or_byte = "or byte ptr es:[edi],al" parm [al] modify exact [];
extern void xor_byte(unsigned char);
#pragma aux xor_byte = "xor byte ptr es:[edi],al" parm [al] modify exact [];

void and_byte_run(unsigned count);
#pragma aux and_byte_run parm [ebx] modify exact [eax ebx esi edi];
void and_byte_run(unsigned count)
{
    do {
        and_byte(next_shifted());
        set_destination(destination() + 1);
    } while (--count);
}

/* AL carries the pixels and CH the mask. The driver uses the
 * register-destination form of AND AL,CH for both operations. */
extern unsigned char masked_source(void);
#pragma aux masked_source = 0x22 0xc5 value [al] modify exact [eax];

void or_masked_byte(void);
#pragma aux or_masked_byte modify exact [eax];
void or_masked_byte(void)
{
    or_byte(masked_source());
}

void or_byte_run(unsigned count);
#pragma aux or_byte_run parm [ebx] modify exact [eax ebx esi edi];
void or_byte_run(unsigned count)
{
    do {
        or_byte(next_shifted());
        set_destination(destination() + 1);
    } while (--count);
}

void xor_masked_byte(void);
#pragma aux xor_masked_byte modify exact [eax];
void xor_masked_byte(void)
{
    xor_byte(masked_source());
}

void xor_byte_run(unsigned count);
#pragma aux xor_byte_run parm [ebx] modify exact [eax ebx esi edi];
void xor_byte_run(unsigned count)
{
    do {
        xor_byte(next_shifted());
        set_destination(destination() + 1);
    } while (--count);
}

typedef void MaskOperation(void);
#pragma aux MaskOperation modify exact [eax];
typedef void RunOperation(unsigned);
#pragma aux RunOperation parm [ebx] modify exact [eax ebx esi edi];

extern MaskOperation replace_masked_byte;
extern RunOperation replace_byte_run;
extern MaskOperation and_masked_byte;
extern MaskOperation *volatile masked_byte_op;
extern RunOperation *volatile byte_run_op;

#pragma aux select_bitmap_replace "BitReplace"
void select_bitmap_replace(void)
{
    masked_byte_op = replace_masked_byte;
    byte_run_op = replace_byte_run;
}

#pragma aux select_bitmap_and "BitAnd"
void select_bitmap_and(void)
{
    masked_byte_op = and_masked_byte;
    byte_run_op = and_byte_run;
}

#pragma aux select_bitmap_or "BitOr"
void select_bitmap_or(void)
{
    masked_byte_op = or_masked_byte;
    byte_run_op = or_byte_run;
}

#pragma aux select_bitmap_xor "BitXor"
void select_bitmap_xor(void)
{
    masked_byte_op = xor_masked_byte;
    byte_run_op = xor_byte_run;
}
