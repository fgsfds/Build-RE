/* The initial draw action is replacement. The two callbacks have
 * distinct register contracts, also used by graphics_bitmap_bits.c. */
typedef void MaskOperation(void);
#pragma aux MaskOperation modify exact [eax];
typedef void RunOperation(unsigned);
#pragma aux RunOperation parm [ebx] modify exact [eax ebx esi edi];

extern MaskOperation replace_masked_byte;
extern RunOperation replace_byte_run;
MaskOperation *volatile masked_byte_op = replace_masked_byte;
RunOperation *volatile byte_run_op = replace_byte_run;
