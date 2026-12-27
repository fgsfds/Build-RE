// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern long lot7p_copy_phase;
extern unsigned char lot7p_vesa_bank_shift, lot7p_current_bank;
extern void lot7p_write_port_word(unsigned, unsigned);
#pragma aux lot7p_write_port_word parm [eax] [edx] modify exact [eax edx]

extern void select_bank(unsigned short);
#pragma aux select_bank = "mov ax,0x4f05" "xor bx,bx" "int 0x10" parm [dx] modify exact [eax ebx]

/* Each pass packs every other pixel. The plane mask selects the pair
   to update and the second pass starts one byte farther into the row. */
extern void copy_planes(unsigned, const unsigned char *, unsigned);
#pragma aux copy_planes = "more:" "mov al,[esi+4]" "mov ah,[esi+6]" "shl eax,16" \
    "mov al,[esi]" "mov ah,[esi+2]" "add esi,8" "mov [edi],eax" "add edi,4" "dec ecx" "jnz more" \
    parm [edi] [esi] [ecx] modify exact [eax ecx edi esi]
extern void lot7p_return_palette(void);
#pragma aux lot7p_return_palette aborts modify exact []

void lot7p_copy_display_buffer(long page, const unsigned char *pixels)
{
    union { long value; unsigned short number; unsigned char low; } bank;

    /* VBE takes DX but the cache records only DL. */
    bank.value = lot7p_copy_phase * 2 + page * 2;
    bank.number <<= lot7p_vesa_bank_shift;
    if (bank.low != lot7p_current_bank) {
        lot7p_current_bank = bank.low;
        select_bank(bank.number);
    }

    lot7p_write_port_word(0x3c4, 0x302);
    copy_planes(0xa0000, pixels, 8000);
    lot7p_write_port_word(0x3c4, 0xc02);
    copy_planes(0xa0000, pixels + 1, 8000);
    lot7p_return_palette();
}
