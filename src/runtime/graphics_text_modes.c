/* Watcom GRAPH.LIB text row selection and BIOS font programming. */
typedef unsigned char Byte;
typedef struct {
    short width, height, columns, rows, colors, bits, pages;
    unsigned short mode, adapter, monitor;
} Config;
typedef struct { short row, col; } Position;

extern short _ErrorStatus, _CurrActivePage, _CurrVisualPage, _GrCursor;
extern short _Tx_Row_Min, _Tx_Row_Max, _Tx_Col_Min, _Tx_Col_Max;
extern Config _ConfigBuffer;
extern Position _TextPos;
extern Byte _GrMode;
extern unsigned _BiosOff;
extern __segment _BiosSeg;
extern void _InitState(void), _CalcNumPages(void), _PaletteInit(void);
extern short _setvideomode(short);

extern short bios(int, int, int, int);
#pragma aux bios = "push bp" "int 10h" "pop bp" \
    parm [eax] [edx] [ecx] [ebx] value [ax] modify exact [eax ebx ecx edx];
extern void restore_mode(short, int, int, int);
#pragma aux restore_mode = "push bp" "int 10h" "pop bp" \
    parm [ax] [edx] [ecx] [ebx] modify exact [eax ebx ecx edx];
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outpw)
/* The BIOS character generator addresses 4096 words at A000:0000.
 * Preserve the historical xor eax,eax and mov edi,eax encodings. */
extern void font_plane(void);
#pragma aux font_plane = "push es" "mov eax,0a000h" "mov es,ax" \
    "db 33h,0c0h" "db 8bh,0f8h" \
    "mov ecx,1000h" "fill:" "stosw" "inc al" "loop fill" "pop es" modify exact [eax ecx edi];

#define BIOS_BYTE(offset) (*((Byte __far *)((__segment)_BiosSeg :> (Byte *)(_BiosOff + (offset)))))
/* The BIOS returns columns in AH and a mode with a no-clear bit in AL.
 * Clear that bit first and then discard the column count. */
#define VIDEO_MODE() (mask_mode(bios(0xf00, 0, 0, 0) & ~0x80) & 0xff)
#define RESET_MODE() restore_mode(VIDEO_MODE(), 0, 0, 0)
#define BIOS(service) bios(service, 0, 0, 0)
#define CURSOR(shape) bios(0x100, 0, shape, 0)

/* Register-only constraints keep the selected font and row count across
 * the BIOS mode reset. End the ESI lifetime at the EGA decrement.
 * The mask leaves only AX live from the BIOS call. */
extern short mask_mode(short);
#pragma aux mask_mode = parm nomemory [ax] value [ax] modify exact nomemory [edx ecx ebx];
extern int use_edi(int);
#pragma aux use_edi = parm nomemory [edi] value [edi] modify exact nomemory [];
extern int crtc_port(int);
#pragma aux crtc_port = parm nomemory [edx] value [edx] modify exact nomemory [];
extern int use_edx(int);
#pragma aux use_edx = parm nomemory [edx] value [edx] modify exact nomemory [esi];
extern int use_eax(int);
#pragma aux use_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
extern int use_esi(int);
#pragma aux use_esi = parm nomemory [esi] value [esi] modify exact nomemory [];
/* Watcom evaluates the register arguments for these internal calls in
 * reverse order. The signed row number is a short, the scan code an int. */
typedef void RowLoad(short, int, int);
#pragma aux RowLoad parm reverse [ebx] [edx] [eax] modify exact [eax edx ebx];
typedef void FontLoad(int, int, int);
#pragma aux FontLoad parm reverse [ebx] [edx] [eax] modify exact [eax edx ebx];

static void TextModeRows(short);
static void GrModeRows(int);
static void Load_25(void);
static void Load_VGA(int, int, int);
static void Load_EGA(short, int, int);
static void Load_MCGA(short, int, int);

short _settextrows(short requested)
{
    short rows;

    _ErrorStatus = 0;
    _InitState();
    if (_GrMode)
        GrModeRows(requested);
    else
        TextModeRows(requested);
    if (_ErrorStatus)
        return 0;
    rows = BIOS_BYTE(0x84) + 1;
    if (rows == 1)
        rows = 25;
    _ConfigBuffer.rows = rows;
    if (!_GrMode)
        _CalcNumPages();
    _PaletteInit();
    _Tx_Row_Min = 0;
    _Tx_Col_Min = 0;
    _TextPos.row = 0;
    _TextPos.col = 0;
    _CurrVisualPage = 0;
    _Tx_Row_Max = _ConfigBuffer.rows - 1;
    _Tx_Col_Max = _ConfigBuffer.columns - 1;
    _CurrActivePage = 0;
    BIOS(0x500);
    return _ConfigBuffer.rows;
}

static void TextModeRows(short rows)
{
    if (rows == -1) {
        switch (_ConfigBuffer.adapter) {
        case 4: case 6: case 7:
            rows = 50;
            break;
        case 5:
            rows = _ConfigBuffer.monitor == 2 ? 25 : 43;
            break;
        default:
            return;
        }
    }
    if (rows == 25) {
        Load_25();
        return;
    }
    switch (_ConfigBuffer.adapter) {
    case 6: case 7:
        switch (rows) {
        case 28: ((FontLoad *)Load_VGA)(0x1202, 0x1111, 0xb0c); break;
        case 43: ((FontLoad *)Load_VGA)(0x1201, 0x1112, 0x607); break;
        case 50: ((FontLoad *)Load_VGA)(0x1202, 0x1112, 0x607); break;
        default: _ErrorStatus = -4; break;
        }
        break;
    case 5:
        if (_ConfigBuffer.monitor == 2) {
            if (rows == 14)
                ((RowLoad *)Load_EGA)(rows, 0x1111, 0xb0c);
            else
                _ErrorStatus = -4;
        } else {
            if (rows == 43)
                ((RowLoad *)Load_EGA)(rows, 0x1112, 0x600);
            else
                _ErrorStatus = -4;
        }
        break;
    case 4:
        switch (rows) {
        case 40: ((RowLoad *)Load_MCGA)(rows, 0x1112, 0x404); break;
        case 50: ((RowLoad *)Load_MCGA)(rows, 0x1112, 0x303); break;
        default: _ErrorStatus = -4; break;
        }
        break;
    default:
        _ErrorStatus = -1;
    }
}

static void GrModeRows(int requested)
{
    int font;
    int rows = use_esi(requested);
    switch (_ConfigBuffer.mode) {
    case 15: case 16:
        switch ((short)requested) {
        case 25: font = 0x1122; break;
        case -1: rows = 43; /* fall through */
        case 43: font = 0x1123; break;
        default: _ErrorStatus = -4; return;
        }
        break;
    case 17: case 18:
        switch ((short)requested) {
        case 30: font = 0x1124; break;
        case 34: font = 0x1122; break;
        case -1: rows = 60; /* fall through */
        case 60: font = 0x1123; break;
        default: _ErrorStatus = -4; return;
        }
        break;
    default:
        _ErrorStatus = -1;
        return;
    }
    font = use_edi(font);
    RESET_MODE();
    if (_ConfigBuffer.adapter == 5)
        bios(font, use_edx(rows) - 1, 0, 0);
    else
        bios(use_eax(font), rows, 0, 0);
    _GrCursor = 0;
}

static void Load_25(void)
{
    RESET_MODE();
    BIOS_BYTE(0x87) &= 0xfe;
    CURSOR(0x607);
    _GrCursor = 1;
}

static void Load_VGA(int scan, int font, int cursor)
{
    font = use_esi(font);
    bios(scan, 0, 0, 0x30);
    RESET_MODE();
    BIOS(0x500);
    BIOS(font);
    CURSOR(cursor);
    _GrCursor = 1;
}

static void Load_EGA(short rows, int font, int cursor)
{
    cursor = use_esi(cursor);
    BIOS(0x500);
    RESET_MODE();
    BIOS(font);
    if (rows == 43)
        BIOS_BYTE(0x87) |= 1;
    else
        outpw(crtc_port(0x3d4), 0x1414);
    CURSOR(cursor);
    _GrCursor = 1;
}

static void Load_MCGA(short rows, int font, int cursor)
{
    BIOS(0x500);
    RESET_MODE();
    font_plane();
    BIOS(font & ~0xf0);
    BIOS(0x1103);
    CURSOR(cursor);
    outpw(0x3d4, ((short)cursor & 0xff00) + 9);
    {
        unsigned base = _BiosOff;
        *((Byte __far *)((__segment)_BiosSeg :> (Byte *)(base + 0x84))) = (Byte)(rows - 1);
        *((unsigned short __far *)((__segment)_BiosSeg :> (unsigned short *)(base + 0x85))) = (cursor & 0x100) * 2;
    }
    _GrCursor = 1;
}

short _setvideomoderows(short mode, short rows)
{
    if (_setvideomode(mode))
        return _settextrows(rows);
    return 0;
}
