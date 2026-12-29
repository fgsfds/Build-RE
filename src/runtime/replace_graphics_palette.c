#include "grstate.h"

static unsigned char EGA_Intensity[] = {0, 8, 1, 9};
extern short _ErrorStatus;
extern unsigned char _GrMode;
extern long _CnvColour(long color);
#pragma aux _CnvColour modify exact [eax];
static long GetPalette(short index);
#pragma aux GetPalette modify exact [eax];
static void PutPalette(int index, long rgb);
#pragma aux PutPalette modify exact [eax edx];
extern void upload_palette_for_mode(const long *colors, short count);
#pragma aux upload_palette_for_mode "_RemapNum_" modify exact [eax edx];

/* Keep the loop counter out of ECX across the palette write. */
extern void palette_ecx(void);
#pragma aux palette_ecx = modify exact [ecx];

/* Preserve RGB in EBX and the sign-extended index in EDX during the read. */
extern long rgb_in_ebx(long);
#pragma aux rgb_in_ebx = parm [ebx] value [ebx] modify exact [];
extern int index_in_edx(int);
#pragma aux index_in_edx = parm [edx] value [edx] modify exact [];

long _remappalette(short index, long rgb)
{
    long previous;
    rgb = rgb_in_ebx(rgb);
    if (index < 0 || index >= _ConfigBuffer.video.colors) {
        _ErrorStatus = -4;
        return -1;
    }
    if (_ConfigBuffer.video.adapter < 4) {
        _ErrorStatus = -1;
        return -1;
    }
    previous = GetPalette(index);
    PutPalette(index_in_edx(index), rgb);
    return previous;
}

/* Keep the fallback loop palette pointer in its original register. */
extern const long *colors_in_ebx(const long *colors);
#pragma aux colors_in_ebx = parm [ebx] value [ebx] modify exact [];
extern short _FastMap(const long *colors, short count);
#pragma aux _FastMap modify exact [eax edx];

#pragma aux _RemapNum modify exact [eax edx ecx];
void _RemapNum(const long *colors, short count)
{
    short i;
    colors = colors_in_ebx(colors);
    if (_ConfigBuffer.video.adapter != 5 && _FastMap(colors, count))
        return;
    for (i = 0; i < count; i++) {
        PutPalette(i, colors[i]);
        palette_ecx();
    }
}

long _remapallpalette(const long *colors)
{
    short count;
    if (_ConfigBuffer.video.adapter < 4 || _ConfigBuffer.video.mode == 7 || _ConfigBuffer.video.mode == 15) {
        _ErrorStatus = -1;
        return 0;
    }
    if (_GrMode)
        count = _ConfigBuffer.video.colors;
    else
        count = 16;
    upload_palette_for_mode(colors, count);
    return -1;
}

/* The empty pragmas bind C values to registers without adding instructions.
 * Keep RGB in EAX for the legacy search and index in ECX across both paths.
 * DX, SI and DI carry red, green and blue until the BIOS request is known. */
extern int index_in_ecx(int n);
#pragma aux index_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned short word_in_bx(unsigned short value);
#pragma aux word_in_bx = parm [bx] value [bx] modify exact [];
extern short ega_in_dx(short color);
#pragma aux ega_in_dx = "" parm [dx] value [dx] modify exact [];
extern unsigned short palette_channels(unsigned short red, unsigned short green, unsigned int blue,
                                       unsigned short adapter, long original, int index);
#pragma aux palette_channels = parm [dx] [si] [edi] [bx] [eax] [ecx] value [bx] modify exact [eax ebx ecx edx esi edi];
extern long packed_palette_rgb(void);
#pragma aux packed_palette_rgb = value [eax] modify exact [];

extern void dac_pair_to_cx(unsigned pair);
#pragma aux dac_pair_to_cx = parm [ecx] modify exact [];
extern unsigned dac_pair(void);
#pragma aux dac_pair = value [edi] modify exact [];
extern unsigned dac_green(void);
#pragma aux dac_green = value [esi] modify exact [];
extern unsigned dac_red(void);
#pragma aux dac_red = value [edx] modify exact [];
extern int palette_index(void);
#pragma aux palette_index = value [ecx] modify exact [];
extern unsigned dac_pair_in_edi(unsigned value);
#pragma aux dac_pair_in_edi = parm [edi] value [edi] modify exact [];
extern void prepare_dac_color(unsigned red, unsigned green_blue, int index, unsigned service);
#pragma aux prepare_dac_color = parm [edx] [edi] [ebx] [eax] modify exact [eax ebx ecx edx esi edi];

extern unsigned ega_color_word(short color);
#pragma aux ega_color_word = parm [ax] value [eax] modify exact [];
extern unsigned color_in_bx(unsigned word);
#pragma aux color_in_bx = parm [ebx] value [ebx] modify exact [];
extern void prepare_ega_color(unsigned service, unsigned packed, unsigned dx, unsigned cx);
#pragma aux prepare_ega_color = parm [eax] [ebx] [edx] [ecx] modify exact [eax ebx];

extern void write_bios_palette(void);
#pragma aux write_bios_palette = "push bp" "int 10h" "pop bp" modify exact [eax ebx ecx edx];

/* EGA uses the high nibble of each component. The original shifts only
 * the low words before the C expressions widen the indices. */
typedef union { unsigned full; unsigned short word[2]; } PaletteBits;
extern unsigned short green_nibble(unsigned short);
#pragma aux green_nibble = "" parm [si] value [si] modify exact [];
extern unsigned short intensity_in_ax(unsigned short value);
#pragma aux intensity_in_ax = "" parm [ax] value [ax] modify exact [];
extern unsigned component_index(unsigned i);
#pragma aux component_index = parm [eax] value [eax] modify exact [];
extern unsigned short blue_nibble(unsigned short);
#pragma aux blue_nibble = parm [di] value [di] modify exact [];
extern unsigned short red_nibble(unsigned short);
#pragma aux red_nibble = parm [dx] value [dx] modify exact [];

static void PutPalette(int index, long rgb)
{
    unsigned short adapter, mode;
    short color;

    adapter = palette_channels(rgb & 255, (unsigned short)(rgb & 0xff00) >> 8,
                               dac_pair_in_edi((rgb & 0xff0000UL) >> 16),
                               _ConfigBuffer.video.adapter, rgb, index_in_ecx(index));

    if (adapter >= 5) {
        if (adapter <= 5)
            goto ega;
        if (adapter <= 7)
            goto dac;
        return;
    }
    if (adapter != 4)
        goto done;
dac:
    /* INT 10h/1010h takes red in DH, green in CH and blue in CL. */
    prepare_dac_color(dac_red() << 8,
                      dac_pair_in_edi(dac_pair() + (dac_green() << 8)),
                      palette_index(), 0x1010UL);
    dac_pair_to_cx(dac_pair());
    goto bios_write;
ega:
    mode = word_in_bx(_ConfigBuffer.video.mode);
    if (mode == 0xd || mode == 0xe) {
        color = ega_in_dx(_CnvColour(packed_palette_rgb()));
        if (color > 7)
            color |= 0x10;
        color = ega_color_word(color);
    } else {
        unsigned short green, blue, red, color_pair;
        PaletteBits bits;

        bits.full = dac_green();
        bits.word[0] >>= 4;
        green = intensity_in_ax(
            EGA_Intensity[component_index(green_nibble(bits.word[0]))]);
        color_pair = word_in_bx(green);
        bits.full = dac_pair();
        bits.word[0] >>= 4;
        color_pair += green;
        blue = intensity_in_ax(
            EGA_Intensity[component_index(blue_nibble(bits.word[0]))]);
        bits.full = dac_red();
        bits.word[0] >>= 4;
        color_pair += blue;
        red = EGA_Intensity[component_index(red_nibble(bits.word[0]))];
        color = ega_color_word((red << 2) + color_pair);
    }
    /* INT 10h/1000h takes the EGA color in BH and the palette index in BL. */
    prepare_ega_color(0x1000UL,
                      color_in_bx(color_in_bx(ega_color_word(color)) << 8)
                      + palette_index(), 0, 0);
bios_write:
    write_bios_palette();
done:
    return;
}

/* The fallback path preserves the color carried in EBX. */
extern long incoming_palette_value(void);
#pragma aux incoming_palette_value = value [ebx] modify exact [];
extern long palette_value_in_ebx(long value);
#pragma aux palette_value_in_ebx = parm [ebx] value [ebx] modify exact [];
extern unsigned short read_dac_pair(int service, short index);
#pragma aux read_dac_pair = "push ebp" "int 10h" "pop ebp" "xchg ch,cl" parm [eax] [ebx] value [cx] modify exact [eax ebx ecx edx];
/* DH still holds red after the BIOS call. Keep the original MOV AL,DH
 * direction bit since Watcom's assembler selects the other encoding. */
extern long pack_dac_red(long pair);
#pragma aux pack_dac_red = 0x8a 0xc6 parm [eax] value [eax] modify exact [eax];

static long GetPalette(short index)
{
    long rgb;
    unsigned short adapter;

    rgb = palette_value_in_ebx(incoming_palette_value());
    adapter = (unsigned short)_ConfigBuffer.video.adapter;
    switch (adapter) {
    case 4:
    case 6:
    case 7:
        rgb = pack_dac_red((long)read_dac_pair(0x1015, index) << 8);
        break;
    case 5:
        rgb = 0;
        break;
    }
    return palette_value_in_ebx(rgb);
}
