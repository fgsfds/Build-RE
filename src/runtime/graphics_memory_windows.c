extern unsigned char dos_extender_type;
extern unsigned char extender_flags;
extern unsigned short low_memory_selector, saved_data_selector;
extern unsigned short bios_data_selector, mono_text_selector, color_text_selector, graphics_selector, video_rom_selector;
extern unsigned long bios_data_offset, mono_text_offset, color_text_offset, graphics_offset, video_rom_offset;

/* The flat model supplies DS when widening a near address to DX:EAX.
 * Only the selector word is published to the graphics windows. */
extern unsigned long read_data_selector(const volatile void __far *);
#pragma aux read_data_selector = parm [dx eax] value [edx] modify exact [edx];
extern unsigned long low_selector_in_ax(unsigned short selector);
#pragma aux low_selector_in_ax = "" parm [ax] value [eax] modify exact [];

extern unsigned long selector_in_eax(unsigned long selector);
#pragma aux selector_in_eax = "" parm [eax] value [eax] modify exact [];

void initialize_graphics_memory_windows(void)
{
    unsigned long selector;
    unsigned long window_selector;

    saved_data_selector = read_data_selector(&selector);
    if (dos_extender_type == 1 || dos_extender_type == 9)
        selector = read_data_selector(&bios_data_selector);
    else if (extender_flags)
        selector = low_selector_in_ax(low_memory_selector);
    else
        return;

    window_selector = selector_in_eax(selector);
    bios_data_offset = 0x400;
    mono_text_offset = 0xb0000;
    color_text_offset = 0xb8000;
    graphics_offset = 0xa0000;
    video_rom_offset = 0xc0000;
    bios_data_selector = window_selector;
    mono_text_selector = window_selector;
    color_text_selector = window_selector;
    graphics_selector = window_selector;
    video_rom_selector = window_selector;
}
