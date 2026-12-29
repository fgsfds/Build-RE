/* GRAPH globals, including DOS extender segment and aperture defaults. */
#include "grstate.h"

typedef struct { short x, y; } PixelPoint;
typedef struct { double x, y; } WorldPoint;
typedef struct {
    short invert;
    float x1, y1, x2, y2;
} GraphicsWindow;

extern unsigned char _StdFont[];

unsigned char _StartUp = 1, _GrMode = 0;
short _ErrorStatus = 0;
PixelPoint _CurrPos = { 0 }, _LogOrg = { 0 };
unsigned char _Clipping = 1, _CharAttr = 7;
short _Wrap = 1, _CursState = 1, _GrCursor = 0;
short _CurrActivePage = 0, _CurrVisualPage = 0;
unsigned long _CurrBkColor = 0;
short _CurrColor = 0, _Palette = 3;
unsigned char _FillMask[8] = { 255, 255, 255, 255, 255, 255, 255, 255 };
unsigned char _DefMask[8] = { 255, 255, 255, 255, 255, 255, 255, 255 };
unsigned char _HaveMask = 0;
short _Transparent = 1;
short _PaRf_x = 0, _PaRf_y = 0;
short _LineStyle = -1, _StyleWrap = 0, _PlotAct = 0;
TextSettings _TextSettings = { 1 };
unsigned char *_CurrFont = _StdFont;
/* The archive exports this zeroed area. Its arc fields are unused here. */
unsigned char _ArcInfo[32] = { 0 };
WorldPoint _CurrPos_w = { 0, 0 };
GraphicsWindow _Window = { 1, 0, 0, 1, 1 };
unsigned short _BiosSeg = 0x34;
short _MonoSeg = 0x1c, _CgaSeg = 0x1c;
short _EgaSeg = 0x1c;
unsigned short _RomSeg = 0x34;
unsigned long _BiosOff = 0x400, _MonoOff = 0, _CgaOff = 0, _EgaOff = 0;
unsigned long _RomOff = 0xc0000;
GraphicsConfiguration *_CurrState = &_ConfigBuffer;

/* WCC386 groups uninitialized globals by alignment and identifier hash.
 * These source names give the original order within each group. The
 * aliases preserve the GRAPH exports used by the other drivers. */
#pragma aux set_video_bank "__SetVGAPage"
#pragma aux svga_type "__SVGAType"
#pragma aux stack_segment_selector "__StackSeg"
#pragma aux text_cursor_shape "__CursorShape"
#pragma aux rightmost_column "__Tx_Col_Max"
#pragma aux left_column "__Tx_Col_Min"
#pragma aux default_video_mode "__DefMode"
#pragma aux bank_shift "__VGAGran"

void (*set_video_bank)(short);
ScreenPixel _Screen;
TextPosition _TextPos;
GraphicsConfiguration _ConfigBuffer;
short svga_type;
unsigned short stack_segment_selector;
short _DefTextRows, text_cursor_shape;
short rightmost_column, _Tx_Row_Max, left_column, _Tx_Row_Min;
short default_video_mode;
unsigned char bank_shift, _VGAPage;
