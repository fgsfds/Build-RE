/* GRAPH world coordinates, viewport conversion and scale factors. */
#include "grstate.h"

typedef struct { short x, y; } PixelPoint;
typedef struct { double x, y; } WorldPoint;
typedef union {
    WorldPoint point;
    struct { unsigned long x_low, x_high, y_low, y_high; } words;
} WorldWords;

#pragma pack(push, 1)
extern struct {
    short invert;
    float x1, y1, x2, y2;
} _Window;
#pragma pack(pop)

extern PixelPoint _LogOrg;
extern WorldPoint _CurrPos_w;

/* Keep GRAPH's private names and Y/X, Y/X storage order. WCC386
 * places these statics by identifier, independently of declaration order. */
#pragma aux viewport_scale_x "_XScale1"
#pragma aux viewport_scale_y "_YScale1"
#pragma aux viewport_extent_x "_XScale2"
#pragma aux viewport_extent_y "_YScale2"
static float viewport_scale_x, viewport_scale_y, viewport_extent_x, viewport_extent_y;

extern short _GraphMode(void);
#pragma aux _GraphMode modify exact [eax];

long _WtoPhysX(double x)
{
    float offset = (float)x - _Window.x1;
    short displacement = (long)(offset * viewport_scale_x);
    return (long)displacement + _ConfigBuffer.clip_left;
}

short _WtoPhysY(double y)
{
    float offset;
    short displacement;
    if (_Window.invert)
        offset = _Window.y2 - (float)y;
    else
        offset = (float)y - _Window.y2;
    displacement = (long)(offset * viewport_scale_y);
    return displacement + _ConfigBuffer.clip_top;
}

long _WtoScaleX(double x)
{
    float scaled = ((float)_ConfigBuffer.video.width * (float)x) * viewport_extent_x;
    return (long)scaled;
}

long _WtoScaleY(double y)
{
    float scaled = ((float)_ConfigBuffer.video.height * (float)y) * viewport_extent_y;
    return (long)scaled;
}

/* The result buffer survives in ESI. Keep X in CX and Y in DI across
 * the mode test. This register constraint emits no instructions. */
extern short x_in_cx(short x);
#pragma aux x_in_cx = "" parm [cx] value [cx] modify exact [esi];
#pragma aux _getwindowcoord modify exact [eax esi edx];
WorldPoint _getwindowcoord(short x, short y)
{
    WorldPoint point;
    float scaled_y;
    if (_GraphMode()) {
        point.x = _Window.x1
            + (_Window.x2 - _Window.x1) * (float)(x_in_cx(x) + _LogOrg.x - _ConfigBuffer.clip_left)
            / (float)(_ConfigBuffer.clip_right - _ConfigBuffer.clip_left);
        scaled_y = (float)(y + _LogOrg.y - _ConfigBuffer.clip_top)
            / (float)(_ConfigBuffer.clip_bottom - _ConfigBuffer.clip_top);
        if (_Window.invert)
            point.y = _Window.y2 - scaled_y * (_Window.y2 - _Window.y1);
        else
            point.y = scaled_y * (_Window.y1 - _Window.y2) + _Window.y2;
    } else {
        point.x = 0.0;
        point.y = 0.0;
    }
    return point;
}

extern PixelPoint _getviewcoord_w(double, double);
#pragma aux _getviewcoord_w value struct [eax] modify exact [eax edx ebx ecx];

PixelPoint _getviewcoord_w(double x, double y)
{
    PixelPoint point;
    short second;
    if (_GraphMode()) {
        point.x = (short)_WtoPhysX(x) - _LogOrg.x;
        second = _WtoPhysY(y) - _LogOrg.y;
    } else {
        point.x = second = 0;
    }
    point.y = second;
    return point;
}

/* Stack entry for callers passing two doubles in memory. */
extern PixelPoint map_coordinate_pair_reversed(double y, double x);
#pragma aux map_coordinate_pair_reversed "_getviewcoord_w_" parm [ebx ecx] [eax edx] value struct [eax] modify exact [eax edx ebx ecx];
extern PixelPoint _getviewcoord_w_87(double, double);
#pragma aux _getviewcoord_w_87 parm routine [] value struct [eax] modify exact [eax];
PixelPoint _getviewcoord_w_87(double x, double y)
{
    return map_coordinate_pair_reversed(y, x);
}

/* Watcom passes the two doubles as four words in these registers. */
extern PixelPoint map_pair_words(unsigned long x_high, unsigned long y_low,
                                 unsigned long x_low, unsigned long y_high);
#pragma aux map_pair_words "_getviewcoord_w_" parm [edx] [ebx] [eax] [ecx] value struct [eax] modify exact [eax edx ebx ecx];
extern PixelPoint _getviewcoord_wxy(const WorldWords *source);
#pragma aux _getviewcoord_wxy value struct [eax] modify exact [eax];

PixelPoint _getviewcoord_wxy(const WorldWords *source)
{
    unsigned long y_low = source->words.y_low;
    return map_pair_words(source->words.x_high, y_low,
                          source->words.x_low, source->words.y_high);
}

/* Return the current world position in the caller's result buffer. */
#pragma aux _getcurrentposition_w modify exact [eax esi];
WorldPoint _getcurrentposition_w(void)
{
    return _CurrPos_w;
}

void _resetscalefactor(void)
{
    float dx, dy;

    dx = _Window.x2 - _Window.x1;
    viewport_scale_x = (float)(_ConfigBuffer.clip_right - _ConfigBuffer.clip_left) / dx;
    viewport_extent_x = 1.0f / dx;
    dy = _Window.invert ? _Window.y2 - _Window.y1
                        : _Window.y1 - _Window.y2;
    viewport_scale_y = (float)(_ConfigBuffer.clip_bottom - _ConfigBuffer.clip_top) / dy;
    viewport_extent_y = 1.0f / dy;
}
