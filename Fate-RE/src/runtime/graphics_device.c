#include "grstate.h"

extern volatile unsigned char _GrMode;
extern short _ErrorStatus;

short _GraphMode(void)
{
    _ErrorStatus = 0;
    if (!_GrMode)
        _ErrorStatus = -3;
    return _GrMode;
}

extern void _CursorOff(void);
#pragma aux _CursorOff modify exact [eax];

short _GrProlog(void)
{
    _ErrorStatus = 0;
    if (!_GrMode)
        _ErrorStatus = -3;
    else
        _CursorOff();
    return _GrMode;
}

extern short _CursState;
/* Transfer directly to the cursor routine when restoration is enabled. */
extern void _CursorOn(void);
#pragma aux _CursorOn aborts modify exact [eax];
/* Keep the disabled cursor's local return separate from _GraphMode.
 * This compiler barrier emits no code. */
extern void cursor_disabled_return(void);
#pragma aux cursor_disabled_return = modify exact [];

void _GrEpilog(void)
{
    if (_CursState == 1)
        _CursorOn();
    cursor_disabled_return();
}

short _InitDevice(short mode)
{
    return _ConfigBuffer.device->initialize(mode);
}

void _FiniDevice(void)
{
    _ConfigBuffer.device->shutdown();
}

void _StartDevice(void)
{
    _ConfigBuffer.device->begin();
}

void _ResetDevice(void)
{
    _ConfigBuffer.device->end();
}
