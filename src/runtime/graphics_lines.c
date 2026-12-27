/* Clip a line, keep the dash pattern in phase and select device callbacks. */
typedef void (*Fragment)(void);
typedef void Setup(short, short, short);
#pragma aux Setup parm [eax] [edx] [ebx] modify exact [eax edx ebx];

typedef struct {
    Fragment lifecycle[4];
    Setup *position;
    Fragment up, left, down, right, plot[4];
} Device;
typedef struct {
    short width, height, columns, rows, colors, bits;
    short pages, mode, adapter, monitor, memory;
    Device *device;
} Configuration;
typedef struct {
    unsigned offset;
    unsigned short selector;
    short color, mask;
} PixelState;

extern Configuration _ConfigBuffer;
extern PixelState _Screen;
extern short _CurrColor, _PlotAct;
extern unsigned short _LineStyle;
extern short _L0LineClip(short *, short *, short *, short *);
#pragma aux _L0LineClip parm reverse [ecx] [ebx] [edx] [eax] modify exact [eax ebx edx ecx];
extern void _StartDevice(void), _ResetDevice(void);
/* The kernel accepts DX:EAX. It ignores the upper half of EDX.
 * These empty constraints keep the segment and color live while
 * WCC386 sign-extends the pattern into ECX. */
extern unsigned line_segment(unsigned short);
#pragma aux line_segment = parm nomemory [dx] value [edx] modify exact nomemory [];
extern int line_pattern(int pattern, unsigned short selector, int color);
#pragma aux line_pattern = parm nomemory [ecx] [dx] [ebx] value [ecx] modify exact nomemory [];
extern void _L0DrawLine(unsigned offset, unsigned selector, int color, int pattern,
                        short mask, short major_delta, short minor_delta,
                        Fragment major_step, Fragment minor_step, Fragment plot);
#pragma aux _StartDevice modify exact [eax];
#pragma aux _ResetDevice modify exact [eax];
extern Fragment hold_plot(Fragment);
#pragma aux hold_plot = parm [esi] value [esi] modify exact [];
#pragma aux _L0DrawLine parm routine [eax] [edx] [ebx] [ecx] [] modify exact [eax ebx edx ecx];
static void _L0Line(short, short, short, short, short, unsigned short);

extern int abs(int);
#pragma intrinsic(abs);

/* Keep the clipped Y origin in DI. The two halves of the four-bit
 * phase mask are applied in CL and CH before the 16-bit rotation. */
extern unsigned short phase_byte(short);
#pragma aux phase_byte = parm nomemory [cx] value [cx] modify exact nomemory [];
extern short original_y(short);
#pragma aux original_y = parm nomemory [di] value [di] modify exact nomemory [];

/* The GRAPH rotate instruction takes the pattern in AX and count in CX. */
extern short rotate_pattern(short, short);
#pragma aux rotate_pattern = "rol ax,cl" parm caller [ax] [cx] value [ax];

void _L1SLine(short x1, short y1, short x2, short y2)
{
    if (!_L0LineClip(&x1, &y1, &x2, &y2))
        _L0Line(x1, y1, x2, y2, _CurrColor, 0xffff);
}

short _L1Line(short x1, short y1, short x2, short y2)
{
    short ox = x1, oy = y1;
    unsigned short style = _LineStyle;
    short dx, dy;

    if (!_L0LineClip(&x1, &y1, &x2, &y2)) {
        /* Advance by the clipped Chebyshev distance, in signed words. */
        if (style != 0xffff && (x1 != ox || y1 != oy)) {
            dx = abs(x1 - ox);
            dy = abs(y1 - original_y(oy));
            if (dx < dy)
                dx = dy;
            style = rotate_pattern(style, phase_byte(dx & ~0xf0) & 0xff);
        }
        _L0Line(x1, y1, x2, y2, _CurrColor, style);
        return 1;
    }
    return 0;
}

extern short in_dx(short);
#pragma aux in_dx = parm [dx] value [dx] modify exact [];
extern Fragment step_in_eax(Fragment);
#pragma aux step_in_eax = parm [eax] value [eax] modify exact [];

static void _L0Line(short x1, short y1, short x2, short y2, short color,
                    volatile unsigned short style)
{
    Device *dev;
    Fragment plot, across, down;
    volatile short last_y, first_y;
    volatile short last_x, twice_y;
    short dx, dy;

    /* Positioning can clobber the incoming endpoint registers. */
    first_y = y1;
    last_x = x2;
    last_y = y2;
    _StartDevice();
    dev = _ConfigBuffer.device;
    plot = hold_plot(dev->plot[_PlotAct]);
    dev->position(x1, y1, color);

    dx = in_dx(last_x) - x1;
    if (dx < 0) {
        dx = -dx;
        across = dev->left;
    } else {
        across = dev->right;
    }
    dy = last_y - first_y;
    if (dy < 0) {
        dy = -dy;
        down = dev->up;
    } else {
        down = dev->down;
    }

    across = step_in_eax(across);
    dx = in_dx(dx);
    twice_y = dy * 2;
    /* The line kernel calls the major step first. A tie uses X. */
    if (dx < dy)
        _L0DrawLine(_Screen.offset, line_segment(_Screen.selector), _Screen.color,
                    line_pattern((short)style, _Screen.selector, _Screen.color),
                    _Screen.mask, twice_y, dx * 2, down, across, plot);
    else
        _L0DrawLine(_Screen.offset, line_segment(_Screen.selector), _Screen.color,
                    line_pattern((short)style, _Screen.selector, _Screen.color),
                    _Screen.mask, dx * 2, twice_y, across, down, plot);
    _ResetDevice();
}
