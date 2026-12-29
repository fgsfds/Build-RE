/* Adapted from Ken Silverman's A.ASM (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
typedef char renderer_shift_long_is_32[(sizeof(long)==4)?1:-1];
extern volatile unsigned char a_patch_0252;
extern volatile unsigned char a_patch_0266;
extern volatile unsigned char a_patch_0182;
extern volatile unsigned char a_patch_01d9;
extern volatile unsigned char a_patch_0206;
extern volatile unsigned char a_patch_0227;
extern volatile unsigned char a_patch_0364;
extern volatile unsigned char a_patch_0255;
extern volatile unsigned char a_patch_01dd;
extern volatile unsigned char a_patch_020a;
extern volatile unsigned char a_patch_022b;
extern volatile unsigned char a_patch_0368;
extern volatile unsigned char a_patch_02a4;
extern volatile unsigned char a_patch_02c3;
extern volatile unsigned char a_patch_02e5;
extern volatile unsigned char a_patch_030a;
extern volatile unsigned long a_patch_01e0;
extern volatile unsigned long a_patch_020d;
extern volatile unsigned long a_patch_022e;
extern volatile unsigned long a_patch_02bb;
extern volatile unsigned long a_patch_02dd;
extern volatile unsigned long a_patch_0302;
extern volatile unsigned long a_patch_0324;
extern volatile unsigned long a_patch_036b;
extern volatile unsigned long a_patch_02a6;
extern volatile unsigned long a_patch_02c5;
extern volatile unsigned long a_patch_02ed;
extern volatile unsigned long a_patch_030c;

/* A.ASM keeps the mask in EDX before reusing CL for the low five
 * count bits. The two register bindings emit no instructions. */
unsigned long renderer_mask(unsigned long);
#pragma aux renderer_mask = parm nomemory [edx] value [edx] modify exact []
unsigned char horizontal_count(unsigned char);
#pragma aux horizontal_count = parm nomemory [cl] value [cl] modify exact []

unsigned long mask_shift_right(unsigned long, unsigned char);
#pragma aux mask_shift_right = "shr edx,cl" parm nomemory [edx] [cl] value [edx] modify exact [edx]

void sethlinesizes(unsigned char xbits, unsigned char ybits, unsigned long buffer);
#pragma aux sethlinesizes parm [eax][ebx][ecx] modify exact [eax ecx edx]

void sethlinesizes(unsigned char xbits, unsigned char ybits, unsigned long buffer)
{
    unsigned long mask;

    a_patch_0252 = xbits;
    a_patch_0266 = xbits;
    a_patch_0182 = xbits;
    xbits = (unsigned char)(0UL - xbits);
    a_patch_01d9 = xbits;
    a_patch_0206 = xbits;
    a_patch_0227 = xbits;
    a_patch_0364 = xbits;
    a_patch_0255 = xbits;
    a_patch_01dd = ybits;
    a_patch_020a = ybits;
    a_patch_022b = ybits;
    a_patch_0368 = ybits;
    a_patch_02a4 = ybits;
    a_patch_02c3 = ybits;
    a_patch_02e5 = ybits;
    a_patch_030a = ybits;

    a_patch_01e0 = buffer;
    a_patch_020d = buffer;
    a_patch_022e = buffer;
    a_patch_02bb = buffer;
    a_patch_02dd = buffer;
    a_patch_0302 = buffer;
    a_patch_0324 = buffer;
    a_patch_036b = buffer;

    mask = renderer_mask(0xffffffffUL);
    xbits = horizontal_count(xbits);
    mask = mask_shift_right(mask, (unsigned char)(xbits - ybits));
    a_patch_02a6 = mask;
    a_patch_02c5 = mask;
    a_patch_02ed = mask;
    a_patch_030c = mask;
}
