#include "grstate.h"

extern short _CurrColor;
extern short _GraphMode(void);
#pragma aux _GraphMode modify exact [eax];
extern short _L2setcolor(long);
#pragma aux _L2setcolor modify exact [eax];

short _getcolor(void)
{
    return _CurrColor;
}

short _setcolor(short color)
{
    if (_GraphMode())
        return _L2setcolor(color);
    return -1;
}

short _L2setcolor(long color)
{
    short previous = _CurrColor;
    _CurrColor = color & (_ConfigBuffer.video.colors - 1);
    return previous;
}
