#include "grstate.h"

extern long labs(long);
#pragma intrinsic(labs)

void _setcharsize(short x, short y)
{
    _TextSettings.width = labs((long)x);
    _TextSettings.height = labs((long)y);
}
