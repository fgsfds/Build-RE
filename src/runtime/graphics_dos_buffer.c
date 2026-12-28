/* DOS and DPMI replace AX, keeping the upper word of EAX. */
typedef union { unsigned long value; unsigned short ax; } GraphicsRequest;

extern unsigned char dos_extender_type;

#pragma pack(push, 1)
struct graphics_dos_buffer {
    unsigned short segment;
    unsigned long offset;
    unsigned short selector;
};
#pragma pack(pop)

/* Preserve the graphics runtime's DPMI and DOS register setup. */
extern void dpmi_free_graphics_buffer(unsigned long request, unsigned short selector);
#pragma aux dpmi_free_graphics_buffer = "int 31h" parm [eax] [dx] modify exact [eax ebx ecx edx];
extern void dos_free_graphics_buffer(unsigned long request, unsigned short segment);
#pragma aux dos_free_graphics_buffer = "int 21h" parm [eax] [cx] modify exact [eax ebx ecx edx];

extern unsigned short selector_in_dx(unsigned short);
#pragma aux selector_in_dx = "" parm [dx] value [dx] modify exact [];
extern unsigned short selector_to_bx(unsigned short);
#pragma aux selector_to_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned long offset_in_eax(unsigned long);
#pragma aux offset_in_eax = "" parm [eax] value [eax] modify exact [];
extern unsigned short segment_in_cx(unsigned short);
#pragma aux segment_in_cx = "" parm [cx] value [cx] modify exact [];

/* Bind the selector to DX and BX before the DPMI interrupt. */
void free_graphics_dos_buffer(const struct graphics_dos_buffer *buffer)
{
    GraphicsRequest request;
    if (dos_extender_type == 1) {
        unsigned short selector = selector_in_dx(buffer->selector);
        request.value = offset_in_eax(buffer->offset);
        selector_to_bx(selector);
        request.ax = 0x101;
        dpmi_free_graphics_buffer(request.value, selector);
    } else {
        unsigned short segment = segment_in_cx(buffer->segment);
        request.value = (unsigned long)buffer;
        request.ax = 0x25c1;
        dos_free_graphics_buffer(request.value, segment);
    }
}

/* Copy the paragraph count to EBX before setting AX. DPMI returns
 * the real-mode segment and selector as two separate words. */
extern int paragraphs_in_ebx(int);
#pragma aux paragraphs_in_ebx = "" parm [ebx] value [ebx] modify exact [];

extern unsigned long dpmi_allocate_paragraphs(unsigned long request, int paragraphs);
#pragma aux dpmi_allocate_paragraphs = "int 31h" "jnc dpmi_result" "sub ax,ax" "sub dx,dx" "dpmi_result:" parm [eax] [ebx] value [eax] modify exact [eax ebx edx];

/* Keep the shifted segment in the upper half of EAX. Copying the
 * returned DX selector to AX completes the packed value. */
extern void high_segment_in_eax(unsigned long);
#pragma aux high_segment_in_eax = "" parm [eax] modify exact [];
extern unsigned short allocation_selector(void);
#pragma aux allocation_selector = "" value [dx] modify exact [];
extern unsigned long packed_allocation(unsigned short);
#pragma aux packed_allocation = "" parm [ax] value [eax] modify exact [];

extern unsigned short dos_allocate_paragraphs(unsigned long request, int paragraphs);
#pragma aux dos_allocate_paragraphs = "int 21h" "jnc dos_segment" "sub ax,ax" "dos_segment:" parm [eax] [ebx] value [ax] modify exact [eax ebx];

extern unsigned long packed_in_edx(unsigned long value);
#pragma aux packed_in_edx = "" parm [edx] value [edx] modify exact [];
extern short success_in_ax(short success);
#pragma aux success_in_ax = "" parm [ax] value [ax] modify exact [];

extern unsigned short selector_in_ax(unsigned short selector);
#pragma aux selector_in_ax = "" parm [ax] value [ax] modify exact [];

short allocate_graphics_dos_buffer(int bytes, struct graphics_dos_buffer *buffer)
{
    int paragraphs, count;
    unsigned long block;
    unsigned short segment, real_segment, selector;
    unsigned long address;
    GraphicsRequest request;

    paragraphs = (bytes + 15) / 16;
    if (dos_extender_type == 1) {
        count = paragraphs_in_ebx(paragraphs);
        request.value = paragraphs;
        request.ax = 0x100;
        high_segment_in_eax(dpmi_allocate_paragraphs(request.value, count) << 16);
        block = packed_allocation(allocation_selector());
        if (!block)
            goto failed;
        buffer->offset = 0;
        selector = selector_in_ax(block);
        real_segment = packed_in_edx(block) >> 16;
        buffer->selector = selector;
        buffer->segment = real_segment;
        return 1;
    }

    if (dos_extender_type < 2 || dos_extender_type > 8)
        goto failed;
    count = paragraphs_in_ebx(paragraphs);
    request.value = paragraphs;
    request.ax = 0x25c0;
    segment = dos_allocate_paragraphs(request.value, count);
    if (!segment)
        return segment;
    buffer->segment = segment;
    address = segment;
    /* Publish the DOS selector before updating the linear offset. */
    *(volatile unsigned short *)&buffer->selector = 0x34;
    buffer->offset = address << 4;
    return success_in_ax(1);

failed:
    return 0;
}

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
