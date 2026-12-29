/* GRAPH mode selection and initialization. Each table entry is a mode
 * word and a near address. Modes 100h and 101h use the same driver. */
#include "grstate.h"

#pragma pack(push, 1)
typedef struct {
    short mode;
    const GraphicsDevice *device;
} VideoMode;
#pragma pack(pop)

extern GraphicsDevice _TextDevice, _GrCGA_4, _GrCGA_6, _GrHGC_11;
extern GraphicsDevice _GrEGA_13, _GrEGA_14, _GrEGA_15, _GrEGA_16;
extern GraphicsDevice _GrVGA_17, _GrVGA_18, _GrVGA_19;
extern GraphicsDevice _GrSVGA_100, _GrSVGA_102, _GrSVGA_103, _GrSVGA_104, _GrSVGA_105;

static VideoMode VideoModes[] = {
    { 0, &_TextDevice }, { 1, &_TextDevice },
    { 2, &_TextDevice }, { 3, &_TextDevice },
    { 4, &_GrCGA_4 }, { 5, &_GrCGA_4 }, { 6, &_GrCGA_6 }, { 7, &_TextDevice },
    { 0x0b, &_GrHGC_11 },
    { 0x0d, &_GrEGA_13 }, { 0x0e, &_GrEGA_14 },
    { 0x0f, &_GrEGA_15 }, { 0x10, &_GrEGA_16 },
    { 0x11, &_GrVGA_17 }, { 0x12, &_GrVGA_18 }, { 0x13, &_GrVGA_19 },
    { 0x100, &_GrSVGA_100 }, { 0x101, &_GrSVGA_100 },
    { 0x102, &_GrSVGA_102 }, { 0x103, &_GrSVGA_103 },
    { 0x104, &_GrSVGA_104 }, { 0x105, &_GrSVGA_105 },
    { -1, 0 }
};

extern short _ErrorStatus, _CursState, _GrCursor, _DefTextRows, _DefMode;
extern unsigned char _GrMode;
extern void _InitState(void);
#pragma aux _InitState modify exact [eax];
static short SelectMode(short request);
#pragma aux SelectMode modify exact [eax];
extern short _InitDevice(short mode);
#pragma aux _InitDevice modify exact [eax];
extern void _FiniDevice(void);
#pragma aux _FiniDevice modify exact [eax];
extern short _settextrows(short rows);
#pragma aux _settextrows modify exact [eax];
static void _InitVariables(void);
#pragma aux _InitVariables modify exact [eax];

/* Retain the incoming mode in SI until the startup-mode check. */
extern short request_in_si(short request);
#pragma aux request_in_si = "" parm [si] value [si] modify exact [];

short _setvideomode(short request)
{
    short mode, previous_mode;
    const GraphicsDevice *previous_device, *next_device;
    const VideoMode *entry;
    _ErrorStatus = 0;
    _InitState();
    mode = SelectMode(request);
    if (mode == -1) {
        _ErrorStatus = -1;
        return 0;
    }
    for (entry = VideoModes;; ++entry) {
        if (entry->mode == -1) {
            _ErrorStatus = -4;
            return 0;
        }
        if (entry->mode == mode)
            break;
    }
    previous_device = _ConfigBuffer.device;
    previous_mode = _ConfigBuffer.video.mode;
    next_device = entry->device;
    if (previous_device)
        _FiniDevice();
    _ConfigBuffer.device = next_device;
    if (!_InitDevice(mode)) {
        _ConfigBuffer.device = previous_device;
        if (previous_device)
            _InitDevice(previous_mode);
        _ErrorStatus = -2;
        return 0;
    }
    _GrMode = _ConfigBuffer.video.bits != 0;
    _GrCursor = _CursState = !_GrMode;
    if (request_in_si(request) == -1)
        _settextrows(_DefTextRows);
    _InitVariables();
    return _ConfigBuffer.video.rows;
}

extern short _SysMonType(void);
#pragma aux _SysMonType modify exact [eax];
/* The BIOS reports the EGA memory configuration in BX. */
extern short query_ega_memory(int query, int service, int reserved_d, int reserved_c);
#pragma aux query_ega_memory = "push bp" "int 10h" "pop bp" parm [ebx] [eax] [edx] [ecx] value [bx] modify exact [eax ebx ecx edx];

static short SelectMode(short request)
{
    unsigned short adapter;
    if (request == -3) {
        adapter = _SysMonType() & 0xff;
        switch (adapter) {
        case 2:
            return 6;
        case 3:
mode_10:
            return 0x10;
        case 4:
mode_0e:
            return 0x0e;
        case 5:
            return 0x0f;
        case 7:
        case 8:
        case 16:
        case 17:
            return 0x12;
        case 10:
        case 11:
        case 12:
            return 0x11;
        case 13:
        case 14:
        case 15:
            return 0x0b;
        default:
            return -1;
        }
    }
    if (request == -2) {
        adapter = _SysMonType() & 0xff;
        switch (adapter) {
        case 2:
            return 4;
        case 3:
            if (query_ega_memory(0x10, 0x1200, 0, 0))
                goto mode_10;
            goto mode_0e;
        case 4:
            return 0x0e;
        case 5:
            return 0x0f;
        case 7:
        case 8:
        case 10:
        case 11:
        case 12:
        case 16:
        case 17:
            return 0x13;
        case 13:
        case 14:
        case 15:
            return 0x0b;
        default:
            return -1;
        }
    }
    if (request == -1)
        return _DefMode;
    return request;
}

extern void _setcharsize(short, short);
#pragma aux _setcharsize modify exact [eax edx];
extern void _settextorient(short, short);
#pragma aux _settextorient modify exact [eax edx];
extern void _settextpath(short);
#pragma aux _settextpath modify exact [eax edx];
/* Leave EDX ready for _settextalign when calling _setcharspacing. */
extern void set_spacing_with_alignment(short prepared_pair_value, short value);
#pragma aux set_spacing_with_alignment "_setcharspacing_" parm [edx] [eax] modify exact [eax];
extern void _settextalign(short, short);
#pragma aux _settextalign modify exact [eax edx];

static void SetTextInfo(void)
{
    long height = _ConfigBuffer.video.height;
    short x = (height * 3) / (_ConfigBuffer.video.rows * 2);
    short y = ((x * _ConfigBuffer.video.width) * 15) / (height * 32);
    _setcharsize(x, y);
    _settextorient(1, 0);
    _settextpath(0);
    set_spacing_with_alignment(0, 0);
    _settextalign(0, 0);
}

typedef struct { short x, y; } PixelPoint;
extern PixelPoint _CurrPos, _LogOrg;
extern struct { double x, y; } _CurrPos_w;
#pragma pack(push, 1)
extern struct {
    short invert;
    float x1, y1, x2, y2;
} _Window;
#pragma pack(pop)

extern short _setclip(unsigned char enabled);
#pragma aux _setclip modify exact [eax];
extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;
extern unsigned char _FillMask[8], _DefMask[8], _HaveMask, _CharAttr;
extern short _PaRf_x, _PaRf_y, _CurrVisualPage, _CurrActivePage;
extern short _LineStyle, _StyleWrap, _PlotAct, _CurrColor;
extern short _Transparent, _Wrap;
extern unsigned long _CurrBkColor;
extern void _PaletteInit(void);
#pragma aux _PaletteInit modify exact [eax];

/* Both pattern arrays have eight bytes. In the small memory model
 * Watcom's size-optimized memcpy saves ES and uses DS for the copy.
 * Bind EDI and ESI before loading the count. This emits no code. */
extern void prepare_pattern_copy(const unsigned char *source, unsigned char *destination);
#pragma aux prepare_pattern_copy = "" parm [esi] [edi] modify exact [];
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy)

extern short palette_index_in_ax(short index);
#pragma aux palette_index_in_ax = "" parm [ax] value [ax] modify exact [];

static void _InitVariables(void)
{
    short color;
    _CurrPos.x = 0;
    _CurrPos.y = 0;
    _LogOrg.x = 0;
    _LogOrg.y = 0;
    _CurrPos_w.x = 0;
    _CurrPos_w.y = 0;
    _Window.invert = 1;
    _Window.x1 = 0;
    _Window.y1 = 0;
    _Window.x2 = 1;
    _Window.y2 = 1;
    _ConfigBuffer.saved_right = _ConfigBuffer.video.width - 1;
    _ConfigBuffer.saved_left = 0;
    _ConfigBuffer.saved_bottom = _ConfigBuffer.video.height - 1;
    _ConfigBuffer.saved_top = 0;
    _setclip(1);
    _TextPos.row = 0;
    _TextPos.column = 0;
    _Tx_Row_Max = _ConfigBuffer.video.rows - 1;
    _Tx_Row_Min = 0;
    _Tx_Col_Min = 0;
    _Tx_Col_Max = _ConfigBuffer.video.columns - 1;
    if (_GrMode)
        SetTextInfo();

    prepare_pattern_copy(_DefMask, _FillMask);
    memcpy(_FillMask, _DefMask, sizeof(_FillMask));
    _HaveMask = 0;
    _PaRf_x = 0;
    _PaRf_y = 0;
    _CharAttr = 7;
    _CurrBkColor = 0;
    _CurrVisualPage = 0;
    _CurrActivePage = 0;
    color = _ConfigBuffer.video.colors;
    _LineStyle = -1;
    _StyleWrap = 0;
    /* The drawing index is the low nibble of the last palette entry. */
    color = palette_index_in_ax(color - 1);
    color = palette_index_in_ax(color & ~0xf0) & 0xff;
    _PlotAct = 0;
    _CurrColor = color;
    _Transparent = 1;
    _ConfigBuffer.current_selector = _ConfigBuffer.video_selector;
    _Wrap = 1;
    _ConfigBuffer.current_offset = _ConfigBuffer.video_offset;
    _PaletteInit();
}

extern const unsigned long _VGA_Colours[];
extern void write_reset_palette_entry(unsigned long color, int index);
#pragma aux write_reset_palette_entry "_remappalette_" parm [edx] [eax] modify exact [eax edx];
extern void upload_legacy_palette(int count, const unsigned long *colors);
#pragma aux upload_legacy_palette "_RemapNum_" parm [edx] [eax] modify exact [eax edx];

/* Register argument order preserves Watcom's original instruction order. */
extern void clear_text_dac_service(unsigned long dx, unsigned long cx, unsigned long bx, unsigned long ax);
#pragma aux clear_text_dac_service = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] modify exact [eax ebx ecx edx esi];
/* Keep the BIOS palette index in ESI and its packed attribute in EDI. */
extern void set_text_index(int);
#pragma aux set_text_index = "" parm [esi] modify exact [eax esi];
extern void set_text_ax(unsigned long);
#pragma aux set_text_ax = "" parm [eax] modify exact [ebx ecx edx];
extern void set_text_bx(unsigned long);
#pragma aux set_text_bx = "" parm [ebx] modify exact [ecx edx];
extern void set_text_cx(unsigned long);
#pragma aux set_text_cx = "" parm [ecx] modify exact [edx];
extern void set_text_dx(unsigned long);
#pragma aux set_text_dx = "" parm [edx] modify exact [];
extern void set_initial_text_attribute(int);
#pragma aux set_initial_text_attribute = "" parm [edi] modify exact [];
extern void first_text_attribute(void);
#pragma aux first_text_attribute = "push bp" "int 10h" "pop bp" modify exact [eax ebx ecx edx esi edi];
extern int text_attribute_service(int index, unsigned long dx, unsigned long cx,
                                  unsigned long attribute, unsigned long ax);
#pragma aux text_attribute_service = "push bp" "int 10h" "pop bp" parm [esi] [edx] [ecx] [ebx] [eax] value [esi] modify exact [eax ebx ecx edx];
extern int current_text_index(void);
#pragma aux current_text_index = "" value [esi] modify exact [];
extern int advance_text_index(int);
#pragma aux advance_text_index = "" parm [esi] value [esi] modify exact [esi];
extern unsigned long current_text_attribute(void);
#pragma aux current_text_attribute = "" value [edi] modify exact [];
extern void advance_text_attribute(unsigned long);
#pragma aux advance_text_attribute = "" parm [edi] modify exact [edi];

void _PaletteInit(void)
{
    int white;

    if (_ConfigBuffer.video.adapter < 4 || _ConfigBuffer.video.mode == 7 ||
        _ConfigBuffer.video.mode == 0x0f)
        return;

    clear_text_dac_service(0, 0, 0x10UL, 0x1010UL);
    set_text_index(0);
    set_text_ax(0x1001);
    set_text_bx(0x1000);
    set_text_cx(0);
    set_text_dx(0);
    /* Copy the zero index to the packed attribute register. */
    set_initial_text_attribute(current_text_index());
    first_text_attribute();
    set_initial_text_attribute(current_text_attribute() << 8);
    {
        int index;
        do {
            index = advance_text_index(text_attribute_service(current_text_index(), 0, 0,
                                       current_text_attribute() | current_text_index(), 0x1000UL) + 1);
            advance_text_attribute(current_text_attribute() + 0x100UL);
        } while (index < 16);
    }

    if (_ConfigBuffer.video.colors == 2) {
        write_reset_palette_entry(0, 0);
        white = 1;
white_entry:
        write_reset_palette_entry(0x3f3f3f, white);
        return;
    }
    if (_ConfigBuffer.video.colors == 4) {
        write_reset_palette_entry(0, 0);
        write_reset_palette_entry(0x3f3f15, 1);
        write_reset_palette_entry(0x3f153f, 2);
        white = 3;
        goto white_entry;
    }
    if (_ConfigBuffer.video.colors >= 16)
        upload_legacy_palette(16, _VGA_Colours);
}
