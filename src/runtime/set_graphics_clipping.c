#include "grstate.h"

extern unsigned char _Clipping;
extern void _resetscalefactor(void);
#pragma aux _resetscalefactor modify exact [eax];

short _setclip(unsigned char enabled)
{
    short previous = _Clipping;
    short bottom;

    _Clipping = enabled;
    if (enabled) {
        _ConfigBuffer.clip_left = _ConfigBuffer.saved_left;
        _ConfigBuffer.clip_right = _ConfigBuffer.saved_right;
        _ConfigBuffer.clip_top = _ConfigBuffer.saved_top;
        bottom = _ConfigBuffer.saved_bottom;
    } else {
        _ConfigBuffer.clip_right = _ConfigBuffer.video.width - 1;
        bottom = _ConfigBuffer.video.height;
        /* Preserve Watcom's ordering of the edge stores around the decrement. */
        *(volatile short *)&_ConfigBuffer.clip_left = 0;
        --bottom;
        *(volatile short *)&_ConfigBuffer.clip_top = 0;
    }
    _ConfigBuffer.clip_bottom = bottom;
    _resetscalefactor();
    return previous;
}
