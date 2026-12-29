extern unsigned short bios_data_selector;
extern unsigned long bios_data_offset;

extern const unsigned char hercules_crtc_registers[];
extern unsigned long mono_video_offset;
extern unsigned short mono_video_selector;

extern int hercules_crtc_port(int port);
#pragma aux hercules_crtc_port = "" parm [edx] value [edx] modify exact [];
/* Clear the entire 32 KiB monochrome aperture through its selector.
 * The BIOS offsets on either side of the fill share EAX. */
extern void __far *_fmemset(void __far *, int, unsigned);
#pragma intrinsic(_fmemset)
extern unsigned long bios_in_eax(unsigned long);
#pragma aux bios_in_eax = "" parm [eax] value [eax] modify exact [];

extern unsigned outp(unsigned, unsigned);
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outp, outpw)

extern short crtc_index_in_di(short index);
#pragma aux crtc_index_in_di = parm [di] value [di] modify exact [];
extern unsigned char mode_byte(unsigned char value, unsigned port);
#pragma aux mode_byte = parm [al] [edx] value [al] modify exact [];

/* Save the BIOS selector in FS at the column write. The last-row
 * store uses that copy while ES remains available for the cursor. */
extern unsigned char __far *bios_byte_in_es(unsigned long);
#pragma aux bios_byte_in_es = parm [edx] value [es edx] modify exact [es];
extern void save_bios_selector(unsigned char __far *address);
#pragma aux save_bios_selector = parm [fs edx] modify exact [fs];
extern unsigned char __far *hercules_last_row(unsigned char __far *address);
#pragma aux hercules_last_row = "" parm [es edx] value [fs edx] modify exact [];
extern unsigned short __far *bios_cursor(unsigned long);
#pragma aux bios_cursor = parm [eax] value [es eax] modify exact [];
extern unsigned char __far *bios_mode_address(unsigned char __far *);
#pragma aux bios_mode_address = parm [es edx] value [es edx] modify exact [];

void program_hercules_graphics(void)
{
    unsigned long address;
    unsigned short selector;
    __segment bios_segment;
    short index;
    unsigned char __far *equipment;
    unsigned char __far *frame;

    equipment = (unsigned char __far *)((__segment)bios_data_selector :> (unsigned char *)(bios_in_eax(bios_data_offset) + 0x10));
    /* Select the monochrome aperture and blank the display during setup. */
    *equipment |= 0x30;
    outp(0x3bf, 1);
    index = 0;
    outp(0x3b8, mode_byte(2, 0x3b8));

    do {
        int command = index + ((int)hercules_crtc_registers[index] << 8);
        int port = hercules_crtc_port(0x3b4);
        index = crtc_index_in_di(index + 1);
        outpw(port, command);
    } while (index < 12);

    address = mono_video_offset;
    selector = mono_video_selector;
    frame = (unsigned char __far *)((__segment)selector :> (unsigned char *)address);
    _fmemset(frame, 0, 0x8000);
    outp(hercules_crtc_port(0x3b8), 10);

    /* BIOS mode, columns, last row and cursor position. */
    address = bios_in_eax(bios_data_offset);
    bios_segment = (__segment)bios_data_selector;
    *bios_mode_address((unsigned char __far *)(bios_segment :>
                      (unsigned char *)(address + 0x49))) = 0x0b;
    save_bios_selector(bios_byte_in_es(address + 0x4a));
    *bios_byte_in_es(address + 0x4a) = 90;
    *hercules_last_row(bios_byte_in_es(address + 0x84)) = 24;
    *bios_cursor(address + 0x50) = 0;
}
