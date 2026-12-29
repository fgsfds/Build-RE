#include "grstate.h"

extern unsigned char _GrMode;
extern long _CurrBkColor;
extern unsigned char _CharAttr;
extern long replace_palette_color_first(long color, short index);
#pragma aux replace_palette_color_first "_remappalette_" parm [edx] [eax] modify exact [eax edx];
extern long _CnvColour(long color);
#pragma aux _CnvColour modify exact [eax];
/* CGA BIOS background-color service. */
extern void bios_set_background(int service, long index, int dx, int cx);
#pragma aux bios_set_background = "push bp" "int 10h" "pop bp" parm [eax] [ebx] [edx] [ecx] modify exact [eax ebx ecx edx];

long _getbkcolor(void)
{
    return _CurrBkColor;
}

long _setbkcolor(long color)
{
    long previous = _CurrBkColor;
    _CurrBkColor = color;
    if (_GrMode) {
        if (_ConfigBuffer.video.adapter == 2 && _ConfigBuffer.video.mode != 6)
            bios_set_background(0xb00, _CnvColour(color), 0, 0);
        else
            replace_palette_color_first(color, 0);
    } else {
        unsigned char index = _CnvColour(color) & 7;
        _CharAttr &= 0x8f;
        _CharAttr |= index << 4;
    }
    return previous;
}
