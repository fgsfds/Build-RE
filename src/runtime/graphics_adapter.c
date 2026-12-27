/* Watcom DOS graphics, GRAPH.LIB member svgainfor.
   The four BIOS calls preserve BP. All other register constraints below
   emit no instructions. The compiler expands the far scans and port I/O. */
extern short type_ax(short);
#pragma aux type_ax = "" parm [ax] value [ax] modify exact [];
extern int saved_bank_ax(int, int);
#pragma aux saved_bank_ax = "" parm [edx] [eax] value [eax] modify exact [];
extern unsigned char flag_cl(unsigned char);
#pragma aux flag_cl = "" parm [cl] value [cl] modify exact [];
extern short cirrus_bios(int, short, int, int);
#pragma aux cirrus_bios = "push bp" "int 10h" "pop bp" \
    parm [edx] [cx] [ebx] [eax] value [ax] modify exact [eax ebx ecx edx];
extern unsigned saved_crtc_ax(unsigned);
#pragma aux saved_crtc_ax = "" parm [eax] value [eax] modify exact [];
extern unsigned short save_crtc_si(unsigned short);
#pragma aux save_crtc_si = "" parm [si] value [si] modify exact [];
extern unsigned vga_port(unsigned);
#pragma aux vga_port = "" parm [edx] value [edx] modify exact [];
extern const char * pattern_edi(const char *);
#pragma aux pattern_edi = "" parm [edi] value [edi] modify exact [eax ecx];
extern const char * pattern_esi(const char *);
#pragma aux pattern_esi = "" parm [esi] value [esi] modify exact [];

enum {
    VESA = 1, VIDEO_7, PARADISE, ATI, TSENG_3000, TSENG_4000,
    OAK, TRIDENT, CHIPS, GENOA, S3, CIRRUS
};

typedef unsigned char byte;
typedef byte __far *Rom;
typedef struct {
    short segment;
    Rom address;
} DosBuffer;

extern short _SVGAType;
extern unsigned _RomOff;
extern unsigned short _RomSeg;
extern short _RMAlloc(int, DosBuffer *);
#pragma aux _RMAlloc parm reverse [edx] [eax];
extern short _RMInterrupt(int, int, int, int, int, int, int);
#pragma aux _RMInterrupt parm [eax] [edx] [ecx] [ebx];
extern void _RMFree(DosBuffer *);

extern int _fmemcmp(const void __far *, const void __far *, unsigned);
extern void __far *_fmemchr(const void __far *, int, unsigned);
extern unsigned inp(unsigned);
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(_fmemcmp, _fmemchr, inp, outp)

extern short video_ax(int, int, int, int);
extern short video_bx(int, int, int, int);
#pragma aux video_ax = "push bp" "int 10h" "pop bp" \
    parm [eax] [edx] [ecx] [ebx] value [ax] modify exact [eax ebx ecx edx];
#pragma aux video_bx = "push bp" "int 10h" "pop bp" \
    parm [eax] [edx] [ecx] [ebx] value [bx] modify exact [eax ebx ecx edx];

/* DX:EDI holds the scan start for Watcom _fmemchr. */
extern Rom search_dx_edi(Rom);
#pragma aux search_dx_edi = "" parm [dx edi] value [dx edi] modify exact [];

#define VIDEO_ROM(pos) ((Rom)((__segment)_RomSeg :> (byte *)(_RomOff + (pos))))

short _SuperVGAType(void)
{
    byte dcc, match;
    short chip_id, bank;
    Rom found, cursor, info;
    short length, value;
    DosBuffer block;
    byte vesa;

    if (_SVGAType)
        return type_ax(_SVGAType);
    dcc = video_ax(0x1a00, 0, 0, 0);
    if (dcc != 0x1a)
        return 0;

    if (!_fmemcmp(VIDEO_ROM(0x7d), pattern_edi("VGA="), 4))
        return PARADISE;
    if (!_fmemcmp(VIDEO_ROM(0x31), pattern_edi("761295520"), 9))
        return ATI;

    /* The library updates the count by the distance to the match and
       advances past it. Keep the two distinct cursor expressions. */
    cursor = VIDEO_ROM(0);
    for (length = 512; length > 0; length -= found - cursor, cursor = found + 1) {
        found = _fmemchr(search_dx_edi(cursor), 'O', length);
        if (!found)
            break;
        if (!_fmemcmp(pattern_esi("OAK"), found, 3))
            return OAK;
    }
    cursor = VIDEO_ROM(0);
    for (length = 512; length > 0; length -= found - cursor, cursor = ++found) {
        found = _fmemchr(search_dx_edi(cursor), 'T', length);
        if (!found)
            break;
        if (!_fmemcmp(pattern_esi("TRIDENT"), found, 7))
            return TRIDENT;
    }

    /* Genoa stores a signed offset to the four identification bytes. */
    info = VIDEO_ROM(0x37);
    value = *(short __far *)info;
    info = VIDEO_ROM(value);
    if (info[0] == 0x77 && info[1] == 0x11 &&
        info[2] == 0x99 && info[3] == 0x66)
        return type_ax(GENOA);
    if (video_bx(0x6f00, 0, 0, 0) == 0x5637)
        return VIDEO_7;
    if ((video_ax(0x5f00, 0, 0, 0) & 255) == 0x5f)
        return CHIPS;

    outp(vga_port(0x3d4), 0x38);
    outp(vga_port(0x3d5), 0x48);
    outp(vga_port(0x3d4), 0x30);
    chip_id = inp(0x3d5) >> 4;
    if (chip_id == 8 || chip_id == 9 || chip_id == 10)
        return S3;

    /* Check both alternating patterns, then restore the original bank.
       Only a writable CRTC 33h distinguishes the two Tseng models. */
    bank = inp(0x3cd);
    outp(0x3cd, 0x55);
    match = flag_cl(0);
    if (inp(0x3cd) == 0x55) {
        outp(0x3cd, 0xaa);
        if (inp(0x3cd) == 0xaa)
            match = 1;
    }
    outp(0x3cd, saved_bank_ax(0x3cd, bank));
    if (match) {
        outp(vga_port(0x3d4), 0x33);
        value = save_crtc_si(inp(0x3d5));
        outp(0x3d5, 5);
        match = inp(0x3d5);
        outp(0x3d5, saved_crtc_ax(value));
        if (match == 5)
            return TSENG_4000;
        return TSENG_3000;
    }

    value = cirrus_bios(0, 0, 0x80, 0x12ff);
    if (value >= 2 && value <= 0x31)
        return CIRRUS;

    /* This release probes VESA last, using a real-mode transfer buffer. */
    if (_RMAlloc(256, &block)) {
        info = block.address;
        value = _RMInterrupt(0x10, 0x4f00, 0, 0, 0, block.segment, 0);
        if (value == 0x4f && info[0] == 'V' && info[1] == 'E' &&
            info[2] == 'S' && info[3] == 'A')
            vesa = 1;
        else
            vesa = 0;
        _RMFree(&block);
        if (vesa)
            return VESA;
    }
    return 0;
}
